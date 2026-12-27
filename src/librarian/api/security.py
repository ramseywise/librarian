"""Access control for the API: who the caller is, CSRF, rate limits, daily spend caps, request logs.

A caller is a bearer credential (an `lk_` key, or the bootstrap token) or a session cookie set by
a login. Cookie-authenticated writes must echo the CSRF cookie in a header (double submit), and a
cookie-authenticated WebSocket must come from our own origin; a bearer credential is never sent by
the browser on its own, so it needs neither.

The day's spend is a row of `chat_usage` in the database, so the cap holds across workers and
restarts. The sign-in limit is shared too (`accounts.rate_limits`); the chat requests-per-window
limit is a per-process burst guard: in memory, each worker counts its own.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
import re
import time
import uuid
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Annotated, Any, NoReturn
from urllib.parse import urlsplit

from fastapi import Depends, HTTPException, WebSocketException
from sqlalchemy import (
    ColumnElement,
    Connection,
    Engine,
    Select,
    and_,
    case,
    delete,
    func,
    insert,
    literal,
    select,
    update,
)
from sqlalchemy.exc import SQLAlchemyError
from starlette.requests import HTTPConnection, Request
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from librarian import accounts
from librarian.accounts import User, rate_limits
from librarian.config import Settings, get_settings
from librarian.db import get_engine, tables, upsert
from librarian.log_config import get_logger
from librarian.pricing import PRICES, TokenUsage, cost_usd, price_for

log = get_logger(__name__)

# Open without a credential: orchestrator probes, and the sign-in routes themselves.
# /admin/reload checks its own credential: a webhook signature, or an admin (api/main.py).
PUBLIC_PATHS = frozenset(
    {"/healthz", "/readyz", "/api/auth/config", "/api/legal/third-party", "/admin/reload"}
)
PUBLIC_PREFIXES = ("/auth/",)
SESSION_COOKIE = "lb_session"
# Readable by the page (not HttpOnly): the client copies it into CSRF_HEADER on every write.
CSRF_COOKIE = "lb_csrf"
CSRF_HEADER = "x-csrf-token"
# Browsers cannot set headers on a WebSocket, so the client sends the token as a subprotocol:
# `new WebSocket(url, ["bearer", token])`. The server accepts with "bearer".
WS_SUBPROTOCOL = "bearer"
_WS_POLICY_VIOLATION = 1008
_WS_INTERNAL_ERROR = 1011


def _bearer_from_header(value: str) -> str | None:
    scheme, _, token = value.partition(" ")
    return token.strip() if scheme.lower() == "bearer" and token.strip() else None


def _bearer_from_subprotocols(value: str) -> str | None:
    parts = [p.strip() for p in value.split(",")]
    if len(parts) == 2 and parts[0] == WS_SUBPROTOCOL and parts[1]:
        return parts[1]
    return None


def token_matches(supplied: str | None, expected: str) -> bool:
    """Constant-time comparison; a missing token never matches."""
    return supplied is not None and hmac.compare_digest(supplied.encode(), expected.encode())


_SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


def _supplied_credential(conn: HTTPConnection) -> str | None:
    if conn.scope["type"] == "websocket":
        return _bearer_from_subprotocols(conn.headers.get("sec-websocket-protocol", ""))
    return _bearer_from_header(conn.headers.get("authorization", ""))


def _deny(conn: HTTPConnection, status: int, detail: str) -> NoReturn:
    if conn.scope["type"] == "websocket":
        code = _WS_POLICY_VIOLATION if status < 500 else _WS_INTERNAL_ERROR
        raise WebSocketException(code=code, reason=detail)
    headers = {"WWW-Authenticate": "Bearer"} if status == 401 else None
    raise HTTPException(status_code=status, detail=detail, headers=headers)


def _resolve_user(conn: HTTPConnection, settings: Settings) -> tuple[User, bool]:
    """(user, by cookie). A bearer credential wins over a cookie.

    An `lk_` key is that key's user, the bootstrap token the owner, a session cookie its user.
    Open mode (no token, no login configured) is the owner whatever is sent.
    """
    supplied = _supplied_credential(conn)
    engine = get_engine()
    if supplied is not None and accounts.is_api_key(supplied):
        user = accounts.resolve_key(engine, supplied)
        if user is None:
            _deny(conn, 401, "Unknown or revoked API key.")
        return user, False
    if settings.open_mode or (settings.api_token and token_matches(supplied, settings.api_token)):
        return accounts.ensure_owner(engine, settings.owner_email), False
    if supplied is not None:
        _deny(conn, 401, "Missing or invalid API token.")
    cookie = conn.cookies.get(SESSION_COOKIE)
    user = accounts.resolve_session(engine, cookie) if cookie else None
    if user is None:
        _deny(conn, 401, "Not signed in.")
    return user, True


def _csrf_ok(conn: HTTPConnection) -> bool:
    cookie = conn.cookies.get(CSRF_COOKIE)
    return bool(cookie) and token_matches(conn.headers.get(CSRF_HEADER), cookie)


def same_origin(conn: HTTPConnection, settings: Settings) -> bool:
    """The Origin header names this host, the public URL, or a CORS origin. No Origin is not ours."""
    origin = conn.headers.get("origin")
    if not origin:
        return False
    allowed = {o.rstrip("/") for o in settings.cors_origin_list}
    if settings.public_url:
        allowed.add(settings.public_url.rstrip("/"))
    return origin.rstrip("/") in allowed or urlsplit(origin).netloc == conn.headers.get("host")


def is_public(path: str) -> bool:
    return path in PUBLIC_PATHS or path.startswith(PUBLIC_PREFIXES)


def current_user(conn: HTTPConnection) -> User | None:
    """App-level dependency: the request's `User`, also set as `request.state.user`.

    401 (HTTP) or a refused handshake (WebSocket) without a valid credential; 403 for a write
    (any method but GET, HEAD, OPTIONS) with a read-only key, or by cookie without the CSRF
    header; a refused handshake for a cookie WebSocket from another origin. None on the public
    paths. Settings are read on each call so a test or a restart-less env change applies. A plain
    function, so FastAPI runs its database lookups in the threadpool.
    """
    if is_public(conn.url.path):
        return None
    return authenticate(conn)


def authenticate(conn: HTTPConnection) -> User:
    """`current_user` without the public-path exemption, for a public route that may also be
    called by a signed-in user (POST /admin/reload: a webhook signature, or an admin)."""
    settings = get_settings()
    try:
        user, by_cookie = _resolve_user(conn, settings)
    except SQLAlchemyError as e:
        log.error("auth.lookup_failed", error=str(e))
        _deny(conn, 503, "Accounts database unavailable.")
    writes = conn.scope["type"] == "http" and conn.scope["method"] not in _SAFE_METHODS
    if writes and "write" not in user.scopes:
        _deny(conn, 403, "This API key is read-only.")
    if by_cookie and writes and not _csrf_ok(conn):
        _deny(conn, 403, "Missing or wrong CSRF token.")
    if by_cookie and conn.scope["type"] == "websocket" and not same_origin(conn, settings):
        _deny(conn, 403, "Cross-origin WebSocket refused.")
    try:
        accounts.touch_seen(get_engine(), user)
    except SQLAlchemyError as e:
        log.warning("auth.touch_failed", error=str(e))
    conn.state.user = user
    return user


def authenticate_bearer(conn: HTTPConnection) -> User:
    """The user named by the bearer credential, for an endpoint where every call is a read
    whatever its method (`/mcp` is all POST): a read-only key is enough. Cookies are refused, so
    another site cannot spend a signed-in visitor's session on it."""
    settings = get_settings()
    if _supplied_credential(conn) is None and not settings.open_mode:
        _deny(conn, 401, "Missing API key.")
    try:
        return _resolve_user(conn, settings)[0]
    except SQLAlchemyError as e:
        log.error("auth.lookup_failed", error=str(e))
        _deny(conn, 503, "Accounts database unavailable.")


def require_user(user: Annotated[User | None, Depends(current_user)]) -> User:
    """Route dependency: the signed-in user (FastAPI resolves `current_user` once per request)."""
    if user is None:
        raise HTTPException(status_code=401, detail="Not signed in.")
    return user


def require_admin(user: Annotated[User, Depends(require_user)]) -> User:
    if not user.is_admin:
        raise HTTPException(status_code=403, detail="Admins only.")
    return user


# Route parameter types: `def route(user: SignedIn)`.
SignedIn = Annotated[User, Depends(require_user)]
Admin = Annotated[User, Depends(require_admin)]


# A hold whose process died before settle or release stops counting after this. Longer than a
# stream's own timeout (agent.loop.STREAM_TIMEOUT_S, 300 s) so a live call is never swept.
RESERVATION_TTL_S = 900
_KEEP_FINISHED = timedelta(days=2)
_SPEND_LOCK = 257_001  # Postgres advisory-lock key serialising reservations
_EPSILON = 1e-9  # float slack so a call that fits exactly is admitted


@dataclass(frozen=True)
class Reservation:
    """An estimate held in today's spend until `ChatLimiter.settle` or `release`. `held` is False
    when no spend cap is on (nothing was held); settle then only records the usage."""

    request_id: str
    user_id: str | None
    day: date
    usd: float
    held: bool


# Most users the chat burst guard tracks at once; it bounds the guard's memory.
BURST_MAX_KEYS = 10_000


class ChatLimiter:
    """Per-process, per-user burst guard plus the shared per-UTC-day spend caps for the chat route.

    The requests-per-window limit (`_hits`) is kept per user (the signed-in user's id, else the
    client address), so one user cannot use up another's allowance. It is per process on purpose:
    with N workers a client can send up to N times the limit. The state is bounded: keys idle for a
    window are dropped, and past `BURST_MAX_KEYS` live keys the least recently active one goes.
    The spend caps, which bound the cost, are the shared ones.

    Spend is a row per user and day; the global cap is their sum. The engine is looked up on
    each call unless one is given, so two limiters on one database behave as two workers.
    """

    def __init__(self, engine: Engine | None = None) -> None:
        self._engine = engine
        self._hits: dict[str, deque[float]] = {}

    def _db(self) -> Engine:
        return self._engine or get_engine()

    def _burst_window(self, key: str, now: float, window: float) -> deque[float]:
        """The key's recent request times, with expired ones and idle keys dropped first."""
        for k in [k for k, q in self._hits.items() if not q or now - q[-1] >= window]:
            del self._hits[k]
        hits = self._hits.get(key)
        if hits is None:
            while len(self._hits) >= BURST_MAX_KEYS:
                del self._hits[min(self._hits, key=lambda k: self._hits[k][-1])]
            hits = self._hits[key] = deque()
        while hits and now - hits[0] >= window:
            hits.popleft()
        return hits

    @staticmethod
    def _today() -> date:
        return datetime.now(UTC).date()

    def _read(self, stmt: Select[Any], *, strict: bool = False) -> float:
        """The statement's number. On a database error: 0.0 (logged), or with `strict` a 503."""
        try:
            with self._db().connect() as conn:
                return float(conn.execute(stmt).scalar() or 0.0)
        except SQLAlchemyError as e:
            log.error("chat.spend_read_failed", error=str(e), fail="closed" if strict else "open")
            if strict:
                raise HTTPException(
                    status_code=503, detail="Chat is unavailable right now. Try again shortly."
                ) from e
            return 0.0

    def spent_usd(self, user_id: str | None = None, *, strict: bool = False) -> float:
        """One user's spend today from the database. When it cannot be read: 0.0 (logged) for a
        display, or with `strict` a 503, which is what the cap uses so it never fails open."""
        t = tables.chat_usage
        return self._read(
            select(t.c.usd).where(t.c.user_key == (user_id or ""), t.c.day == self._today()),
            strict=strict,
        )

    def total_spent_usd(self, *, strict: bool = False) -> float:
        """Everyone's spend today, for the global cap (`strict` as in `spent_usd`)."""
        t = tables.chat_usage
        return self._read(select(func.sum(t.c.usd)).where(t.c.day == self._today()), strict=strict)

    def _priced_model(self, settings: Settings) -> str:
        """The configured model, or the dearest one in the table when it is unknown, so the cap
        errs towards stopping early (an unknown model is refused at startup; this is the backstop)."""
        model = settings.chat_model
        return (
            model if price_for(model) is not None else max(PRICES, key=lambda m: PRICES[m].output)
        )

    def estimate_usd(self, settings: Settings, max_output_tokens: int) -> float:
        """What a call is held at before it is made: its output limit at the model's output rate.
        Not a price (input is not counted): `settle` replaces it with the real cost."""
        return cost_usd(self._priced_model(settings), TokenUsage(output=max_output_tokens))

    def admit(
        self,
        settings: Settings,
        now: float | None = None,
        *,
        user_id: str | None = None,
        user_cap: bool = False,
        max_output_tokens: int = 0,
        client: str | None = None,
    ) -> Reservation:
        """Count one chat request and hold its estimated cost, or raise 429 saying which limit was hit.

        The hold is `reserve`: one conditional statement that adds the estimate to today's spend
        only if the day and the user stay within their caps, so requests that arrive together are
        admitted one after another. The caller must `settle` the returned reservation when the call
        has run, or `release` it when it did not run or failed.

        Fails closed: when a spend cap is on and the day's spend cannot be read, 503 (a cap that
        cannot be checked is not a cap). With both caps at 0 nothing is read or held.

        `user_cap` applies the per-user budget to `user_id` (members; admins have only the global cap).
        The burst window is keyed by `user_id`, else `client` (an address), else one shared key.
        """
        now = time.monotonic() if now is None else now
        limit, window = settings.chat_rate_limit, settings.chat_rate_window_s
        wait = 0
        hits: deque[float] | None = None
        if limit > 0:
            hits = self._burst_window(user_id or client or "", now, window)
            if len(hits) >= limit:
                wait = max(1, int(window - (now - hits[0])) + 1)
                raise HTTPException(
                    status_code=429,
                    detail=f"Too many chat requests: {limit} per {window}s. Retry in {wait}s.",
                    headers={"Retry-After": str(wait)},
                )
        held = self.reserve(
            settings,
            self.estimate_usd(settings, max_output_tokens),
            user_id=user_id,
            user_cap=user_cap,
        )
        if hits is not None:
            hits.append(now)
        return held

    def reserve(
        self,
        settings: Settings,
        usd: float,
        *,
        user_id: str | None = None,
        user_cap: bool = False,
        request_id: str | None = None,
        now: datetime | None = None,
    ) -> Reservation:
        """Hold `usd` against today's global total and, with `user_cap`, the user's row, but only
        while each stays within its cap. 429 when it would not; 503 when the ledger cannot be read.

        The check and the hold are one INSERT ... SELECT ... WHERE statement inside one transaction,
        taken under a Postgres advisory lock (the global cap spans every user's row, so row locks
        alone would let two requests read the same total). The hold is a row in `chat_reservations`
        with a unique `request_id`, and its amount is added to `chat_usage`, so every reader of the
        day's spend sees it. A hold older than `RESERVATION_TTL_S` (a process died between reserve
        and settle) is given back when the next reservation is made.
        """
        request_id = request_id or uuid.uuid4().hex
        budget = settings.chat_daily_budget_usd
        mine = settings.chat_user_daily_budget_usd if user_cap else 0.0
        day = self._today()
        if budget <= 0 and mine <= 0:
            return Reservation(request_id, user_id, day, 0.0, held=False)
        now = now or datetime.now(UTC)
        engine, t, r = self._db(), tables.chat_usage, tables.chat_reservations
        key = user_id or ""
        total_now = (
            select(func.coalesce(func.sum(t.c.usd), 0.0)).where(t.c.day == day).scalar_subquery()
        )
        mine_now = (
            select(func.coalesce(func.sum(t.c.usd), 0.0))
            .where(t.c.day == day, t.c.user_key == key)
            .scalar_subquery()
        )
        fits: list[ColumnElement[bool]] = [literal(True)]
        if budget > 0:
            fits.append(total_now + usd <= budget + _EPSILON)
        if mine > 0:
            fits.append(mine_now + usd <= mine + _EPSILON)
        claim = insert(r).from_select(
            ["request_id", "user_key", "day", "usd", "state", "created_at"],
            select(
                literal(request_id),
                literal(key),
                literal(day),
                literal(usd),
                literal("held"),
                literal(now, type_=r.c.created_at.type),
            ).where(and_(*fits)),
        )
        try:
            with engine.begin() as conn:
                if engine.dialect.name == "postgresql":
                    conn.execute(select(func.pg_advisory_xact_lock(_SPEND_LOCK)))
                self._sweep(conn, now)
                if conn.execute(claim.returning(r.c.request_id)).first() is not None:
                    self._apply(conn, user_id, day, usd, 0, 0, 0)
                    return Reservation(request_id, user_id, day, usd, held=True)
                spent = float(conn.execute(select(total_now)).scalar() or 0.0)
        except SQLAlchemyError as e:
            log.error("chat.spend_read_failed", error=str(e), fail="closed")
            raise HTTPException(
                status_code=503, detail="Chat is unavailable right now. Try again shortly."
            ) from e
        if budget > 0 and spent + usd > budget + _EPSILON:
            raise HTTPException(
                status_code=429,
                detail=(
                    f"Daily chat budget of ${budget:.2f} is spent (estimated). "
                    "It resets at 00:00 UTC."
                ),
            )
        raise HTTPException(
            status_code=429,
            detail=(
                f"Your daily chat budget of ${mine:.2f} is spent (estimated). "
                "It resets at 00:00 UTC."
            ),
        )

    def _sweep(self, conn: Connection, now: datetime) -> None:
        """Give back holds older than the TTL (marked `expired`), and drop settled, released and
        expired rows a couple of days old. Runs inside `reserve`'s transaction, under its lock."""
        r = tables.chat_reservations
        stale = conn.execute(
            update(r)
            .where(r.c.state == "held", r.c.created_at < now - timedelta(seconds=RESERVATION_TTL_S))
            .values(state="expired")
            .returning(r.c.user_key, r.c.day, r.c.usd)
        ).all()
        for key, day, usd in stale:
            self._apply(conn, key or None, day, -usd, 0, 0, 0)
        if stale:
            log.warning("chat.reservations_expired", count=len(stale))
        conn.execute(delete(r).where(r.c.state != "held", r.c.created_at < now - _KEEP_FINISHED))

    @staticmethod
    def _apply(
        conn: Connection,
        user_id: str | None,
        day: date,
        usd: float,
        requests: int,
        input_tokens: int,
        output_tokens: int,
    ) -> None:
        """Add to one user's row for `day` (created if missing). `usd` may be negative; the row
        never goes below zero. An upsert, so concurrent workers do not lose adds."""
        t = tables.chat_usage
        stmt = upsert(conn.engine, t).values(
            user_id=user_id,
            user_key=user_id or "",
            day=day,
            requests=requests,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            usd=max(usd, 0.0),
        )
        grown = t.c.usd + usd
        stmt = stmt.on_conflict_do_update(
            index_elements=["user_key", "day"],
            set_={
                "requests": t.c.requests + stmt.excluded.requests,
                "input_tokens": t.c.input_tokens + stmt.excluded.input_tokens,
                "output_tokens": t.c.output_tokens + stmt.excluded.output_tokens,
                "usd": case((grown < 0, 0.0), else_=grown),
            },
        )
        conn.execute(stmt)

    def settle(self, held: Reservation, settings: Settings, usage: TokenUsage) -> None:
        """The call ran: count it and its tokens, and replace the estimate with its real cost.

        Once per reservation: a second `settle` or a `release` after it does nothing. A hold the
        sweep already gave back (the call outlived `RESERVATION_TTL_S`) is not held any more, so
        the whole cost is added instead of the difference. Never raises: a call that was made is not
        undone by a ledger that failed to record it (the estimate then stays until it expires).
        """
        usd = cost_usd(self._priced_model(settings), usage)
        r = tables.chat_reservations
        tokens = (usage.input + usage.cache_read + usage.cache_write, usage.output)
        try:
            with self._db().begin() as conn:
                day, delta = held.day, usd
                if held.held:
                    claim = (
                        update(r).where(r.c.request_id == held.request_id).values(state="settled")
                    )
                    if conn.execute(claim.where(r.c.state == "held")).rowcount:
                        delta = usd - held.usd
                    elif conn.execute(claim.where(r.c.state == "expired")).rowcount:
                        day = self._today()  # the sweep gave the hold back: add the whole cost
                    else:
                        return  # already settled or released: nothing to add twice
                self._apply(conn, held.user_id, day, delta, 1, *tokens)
        except SQLAlchemyError as e:
            self._note_write_failed(e, usd)

    def release(self, held: Reservation) -> None:
        """The call did not run or failed: take the estimate back. Once only, never raises."""
        if not held.held:
            return
        r = tables.chat_reservations
        try:
            with self._db().begin() as conn:
                won = conn.execute(
                    update(r)
                    .where(r.c.request_id == held.request_id, r.c.state == "held")
                    .values(state="released")
                ).rowcount
                if won:
                    self._apply(conn, held.user_id, held.day, -held.usd, 0, 0, 0)
        except SQLAlchemyError as e:
            self._note_write_failed(e, held.usd)

    @staticmethod
    def _note_write_failed(e: SQLAlchemyError, usd: float) -> None:
        from librarian.api import prom  # prom imports this module

        log.error("chat.spend_write_failed", error=str(e), usd=round(usd, 4))
        prom.note_spend_write_failed()

    def record_usage(
        self, settings: Settings, usage: TokenUsage, user_id: str | None = None
    ) -> None:
        """Add one model call's cost to today's row without a reservation, each token class at its
        own rate (an unknown model is priced as the dearest, as in `estimate_usd`)."""
        usd = cost_usd(self._priced_model(settings), usage)
        try:
            with self._db().begin() as conn:
                self._apply(
                    conn,
                    user_id,
                    self._today(),
                    usd,
                    1,
                    usage.input + usage.cache_read + usage.cache_write,
                    usage.output,
                )
        except SQLAlchemyError as e:
            self._note_write_failed(e, usd)

    def reset(self) -> None:
        """Forget the burst window. The day's spend is in the database and is not touched."""
        self._hits.clear()


chat_limiter = ChatLimiter()


class AuthLimiter:
    """Requests per client address per window to the sign-in routes, counted across all workers.

    The count is a row in the database (`accounts.rate_limits`), so `--workers N` and replicas
    share one limit instead of multiplying it. A small in-process window sits in front as a burst
    guard: it answers floods without a query and still holds when the database is down.

    The address is the TCP peer, or the forwarded one when uvicorn trusts the proxy
    (LIBRARIAN_FORWARDED_ALLOW_IPS). The key is the address for the whole /auth/* group.

    Fail open: if the shared count cannot be read, the request is admitted (logged), and only the
    per-process guard applies. Sign-in needs the same database to create a session, so a flood
    during an outage cannot get anyone in; refusing every sign-in on a limiter fault would turn a
    counter problem into a full login outage.
    """

    def __init__(self, engine: Engine | None = None) -> None:
        self._engine = engine
        self._hits: dict[str, deque[float]] = {}

    def _db(self) -> Engine:
        return self._engine or get_engine()

    def _deny(self, wait: int) -> NoReturn:
        raise HTTPException(
            status_code=429,
            detail=f"Too many sign-in requests. Retry in {wait}s.",
            headers={"Retry-After": str(wait)},
        )

    def __call__(self, request: Request) -> None:
        """Route dependency: 429 with Retry-After when the caller's address is over the limit."""
        settings = get_settings()
        limit, window = settings.auth_rate_limit, settings.auth_rate_window_s
        if limit <= 0:
            return
        addr = request.client.host if request.client else ""
        now = time.monotonic()
        for a in [a for a, q in self._hits.items() if not q or now - q[-1] >= window]:
            del self._hits[a]
        hits = self._hits.setdefault(addr, deque())
        while hits and now - hits[0] >= window:
            hits.popleft()
        if len(hits) >= limit:
            self._deny(max(1, int(window - (now - hits[0])) + 1))
        hits.append(now)
        try:
            shared = rate_limits.hit(self._db(), f"auth:{addr}", window)
        except SQLAlchemyError as e:
            log.error("auth.rate_limit_unavailable", error=str(e), fail="open")
            return
        if shared.hits > limit:
            self._deny(shared.retry_after_s)

    def reset(self) -> None:
        """Forget both the in-process window and the shared counters."""
        self._hits.clear()
        try:
            rate_limits.clear(self._db())
        except SQLAlchemyError as e:
            log.warning("auth.rate_limit_reset_failed", error=str(e))


auth_limiter = AuthLimiter()


def compute_rate_limit(group: str, *, umap: bool = False) -> Callable[..., None]:
    """Route dependency factory: 429 with Retry-After when the caller has made too many requests
    to the `group` of compute routes in the window, counted across workers (`accounts.rate_limits`).

    Keyed by user, so one caller's MCP loop cannot starve another's. Like the feedback limit, it
    fails open when the database cannot be reached: the routes are read-only and the lookup that
    names the caller needs the same database anyway. `umap` takes the lower UMAP limit.
    """
    return _user_rate_limit(group, "umap_rate_limit" if umap else "compute_rate_limit")


def write_rate_limit(group: str) -> Callable[..., None]:
    """Like `compute_rate_limit`, for routes that write a row per call (study results, learning
    events, intake answers) or relay voice signalling: the higher `write_rate_limit`, per user."""
    return _user_rate_limit(group, "write_rate_limit")


def _user_rate_limit(group: str, setting: str) -> Callable[..., None]:
    def check(user: Annotated[User, Depends(require_user)]) -> None:
        settings = get_settings()
        limit: int = getattr(settings, setting)
        window = settings.compute_rate_window_s
        if limit <= 0:
            return
        try:
            shared = rate_limits.hit(get_engine(), f"compute:{group}:{user.id}", window)
        except SQLAlchemyError as e:
            log.error("compute.rate_limit_unavailable", group=group, error=str(e), fail="open")
            return
        if shared.hits > limit:
            raise HTTPException(
                status_code=429,
                detail=f"Too many requests: {limit} per {window}s. Retry in {shared.retry_after_s}s.",
                headers={"Retry-After": str(shared.retry_after_s)},
            )

    return check


_INLINE_SCRIPT_RE = re.compile(r"<script(?P<attrs>[^>]*)>(?P<body>.*?)</script>", re.S | re.I)


def inline_script_hashes(index_html: Path) -> list[str]:
    """CSP `'sha256-...'` sources for the classic inline scripts of the built index.html.

    The theme bootstrap in app/index.html must run before first paint, so it stays inline;
    hashing it keeps `script-src` free of `'unsafe-inline'`. Scripts with `src=` are
    same-origin files and need nothing. A missing file gives no hashes (inline scripts blocked).
    """
    try:
        html = index_html.read_text(encoding="utf-8")
    except OSError:
        return []
    hashes: list[str] = []
    for m in _INLINE_SCRIPT_RE.finditer(html):
        if "src=" in m["attrs"].lower() or not m["body"].strip():
            continue
        digest = base64.b64encode(hashlib.sha256(m["body"].encode("utf-8")).digest()).decode()
        hashes.append(f"'sha256-{digest}'")
    return hashes


def build_csp(script_hashes: list[str]) -> str:
    """CSP for the Vite app. Everything is same-origin (the bundle, KaTeX fonts, /api, /ws, SSE).

    `style-src 'unsafe-inline'` stays: React sets `style=` attributes and index.html has a
    <style> block. `img-src blob: data:` is for slide images (fetched with the bearer token and
    shown from a blob URL) and small inlined assets; `connect-src 'self'` covers fetch, SSE and
    the same-origin WebSocket.
    """
    return "; ".join(
        [
            "default-src 'self'",
            " ".join(["script-src 'self'", *script_hashes]),
            "style-src 'self' 'unsafe-inline'",
            "img-src 'self' data: blob:",
            "font-src 'self' data:",
            "connect-src 'self'",
            "object-src 'none'",
            "base-uri 'self'",
            "form-action 'self'",
            "frame-ancestors 'none'",
        ]
    )


# The interactive docs (EXPOSE_DOCS) load their UI from a CDN; they are off by default.
_NO_CSP_PATHS = ("/docs", "/redoc")


class SecurityHeadersMiddleware:
    """Adds the standard security headers to every HTTP response that does not set them.

    Never overwrites: the course asset routes send their own, stricter CSP and keep it.
    HSTS is not here: it belongs to the TLS terminator (docker/Caddyfile).
    """

    def __init__(self, app: ASGIApp, csp: str) -> None:
        self.app = app
        self._headers = {
            b"content-security-policy": csp.encode(),
            b"x-content-type-options": b"nosniff",
            b"referrer-policy": b"no-referrer",
            b"permissions-policy": b"camera=(), microphone=(), geolocation=(), payment=(), usb=()",
            b"x-frame-options": b"DENY",
        }

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        skip_csp = scope["path"].startswith(_NO_CSP_PATHS)

        async def send_wrapper(message: Message) -> None:
            if message["type"] == "http.response.start":
                present = {k.lower() for k, _ in message.get("headers", [])}
                extra = [
                    (k, v)
                    for k, v in self._headers.items()
                    if k not in present and not (skip_csp and k == b"content-security-policy")
                ]
                message["headers"] = [*message.get("headers", []), *extra]
            await send(message)

        await self.app(scope, receive, send_wrapper)


MAX_REQUEST_BYTES = 16 * 1024 * 1024
"""Ceiling on any one request body (`BodyLimitMiddleware`). The largest legitimate body is a chat
turn or a lab run (about 1 MB); `/mcp` keeps its own 64 KiB cap."""


class _BodyTooLargeError(Exception):
    """Raised inside the receive wrapper once the body passes the ceiling."""


class BodyLimitMiddleware:
    """413 for a request body over `MAX_REQUEST_BYTES`, before any route reads it.

    Checks `Content-Length` up front, and counts the bytes of a chunked body as they arrive, so a
    caller cannot hold the worker's memory by omitting the header.
    """

    def __init__(self, app: ASGIApp, max_bytes: int = MAX_REQUEST_BYTES) -> None:
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        declared = next((v for k, v in scope["headers"] if k == b"content-length"), None)
        if declared is not None and declared.isdigit() and int(declared) > self.max_bytes:
            await self._reject(scope, receive, send)
            return
        seen = 0
        started = False

        async def counting_receive() -> Message:
            nonlocal seen
            message = await receive()
            if message["type"] == "http.request":
                seen += len(message.get("body", b""))
                if seen > self.max_bytes:
                    raise _BodyTooLargeError
            return message

        async def tracking_send(message: Message) -> None:
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
            await send(message)

        try:
            await self.app(scope, counting_receive, tracking_send)
        except _BodyTooLargeError:
            if started:
                raise
            await self._reject(scope, receive, send)

    async def _reject(self, scope: Scope, receive: Receive, send: Send) -> None:
        log.warning("http.body_too_large", method=scope["method"], path=scope["path"])
        response = JSONResponse({"detail": "request body too large"}, status_code=413)
        await response(scope, receive, send)


class RequestLogMiddleware:
    """One `http.request` event per HTTP request: method, path, status, duration, user id.

    The query string, headers and body are never logged, so neither the token nor a chat
    question can reach the log. Streaming responses are timed to their last byte.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        started = time.perf_counter()
        status = 500

        async def send_wrapper(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        finally:
            log.info(
                "http.request",
                method=scope["method"],
                path=scope["path"],
                status=status,
                duration_ms=round((time.perf_counter() - started) * 1000, 1),
                pid=os.getpid(),  # which worker, with --workers N
                user_id=getattr(scope.get("state", {}).get("user"), "id", None),
            )
