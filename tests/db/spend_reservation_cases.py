"""Spend-reservation checks shared by the SQLite suite (`test_db.py`) and the Postgres job
(`test_postgres.py`). Each takes a migrated engine. Not collected: the wrappers are the tests.

Sonnet 5.5 bills $10 per million output tokens, so 2000 output tokens is $0.02.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

import pytest
from fastapi import HTTPException
from sqlalchemy import Engine, create_engine, func, select

from librarian.api.security import RESERVATION_TTL_S, ChatLimiter
from librarian.config import Settings
from librarian.pricing import TokenUsage

CALL = TokenUsage(output=2000)  # $0.02


def settings(budget: float = 0.10, user_budget: float = 1.0) -> Settings:
    return Settings(  # type: ignore[call-arg]
        LIBRARIAN_CHAT_DAILY_BUDGET_USD=budget,
        LIBRARIAN_CHAT_USER_DAILY_BUDGET_USD=user_budget,
        LIBRARIAN_CHAT_RATE_LIMIT=0,
        ANTHROPIC_MODEL="claude-sonnet-5-5",
    )


def spent(engine: Engine) -> float:
    from librarian.db import tables

    with engine.connect() as conn:
        return float(
            conn.execute(select(func.coalesce(func.sum(tables.chat_usage.c.usd), 0))).scalar()
        )


def reservation_state(engine: Engine, request_id: str) -> str | None:
    from librarian.db import tables

    r = tables.chat_reservations
    with engine.connect() as conn:
        return conn.execute(select(r.c.state).where(r.c.request_id == request_id)).scalar()


def check_concurrent_reservations_admit_only_what_fits(engine: Engine) -> None:
    """Cap $0.10, $0.05 already spent: three $0.02 holds do not fit (0.11), so two of 20 do."""
    cfg = settings(0.10)
    ChatLimiter(engine).record_usage(cfg, TokenUsage(output=5000))  # $0.05
    url = engine.url.render_as_string(hide_password=False)
    workers = [ChatLimiter(create_engine(url)) for _ in range(4)]  # separate pools, like workers

    def attempt(i: int) -> bool:
        try:
            workers[i % 4].reserve(cfg, 0.02)
        except HTTPException as e:
            assert e.status_code == 429
            return False
        return True

    with ThreadPoolExecutor(20) as pool:
        admitted = sum(pool.map(attempt, range(20)))
    assert admitted == 2
    assert spent(engine) == pytest.approx(0.09)
    for w in workers:
        w._db().dispose()


def check_a_failed_call_releases_its_reservation(engine: Engine) -> None:
    cfg, limiter = settings(), ChatLimiter(engine)
    held = limiter.reserve(cfg, 0.05)
    assert spent(engine) == pytest.approx(0.05)
    limiter.release(held)  # the call failed
    assert spent(engine) == 0.0
    assert reservation_state(engine, held.request_id) == "released"
    # The freed room is usable again.
    limiter.reserve(cfg, 0.10)


def check_settle_and_release_happen_once(engine: Engine) -> None:
    approx = pytest.approx
    cfg, limiter = settings(), ChatLimiter(engine)
    held = limiter.reserve(cfg, 0.05)
    limiter.settle(held, cfg, CALL)  # real cost $0.02 replaces the $0.05 hold
    assert spent(engine) == approx(0.02)
    limiter.settle(held, cfg, CALL)  # a second settle adds nothing
    limiter.release(held)  # nor does a release after it
    assert spent(engine) == approx(0.02)
    assert reservation_state(engine, held.request_id) == "settled"

    other = limiter.reserve(cfg, 0.05)
    limiter.release(other)
    limiter.release(other)  # twice: still one give-back
    limiter.settle(other, cfg, CALL)  # and a settle after a release adds nothing
    assert spent(engine) == approx(0.02)


def check_a_settle_above_the_estimate_adds_the_difference(engine: Engine) -> None:
    approx = pytest.approx
    cfg, limiter = settings(), ChatLimiter(engine)
    held = limiter.reserve(cfg, 0.01)
    limiter.settle(held, cfg, CALL)
    assert spent(engine) == approx(0.02)


def check_an_abandoned_reservation_expires_and_a_late_settle_counts_once(engine: Engine) -> None:
    approx = pytest.approx
    cfg, limiter = settings(), ChatLimiter(engine)
    long_ago = datetime.now(UTC) - timedelta(seconds=RESERVATION_TTL_S + 60)
    stale = limiter.reserve(cfg, 0.08, now=long_ago)  # a process died before settle or release
    assert spent(engine) == approx(0.08)
    with pytest.raises(HTTPException):
        limiter.reserve(cfg, 0.05, now=long_ago)  # inside the TTL it still counts
    fresh = limiter.reserve(cfg, 0.05)  # this reservation's sweep gives the stale hold back
    assert reservation_state(engine, stale.request_id) == "expired"
    assert spent(engine) == approx(0.05)
    limiter.settle(stale, cfg, CALL)  # the call did finish: its whole cost counts, once
    limiter.settle(stale, cfg, CALL)
    assert spent(engine) == approx(0.07)
    limiter.release(stale)
    assert spent(engine) == approx(0.07)
    limiter.release(fresh)


def check_the_user_cap_holds_per_user(engine: Engine) -> None:
    cfg, limiter = settings(budget=5.0, user_budget=0.05), ChatLimiter(engine)
    limiter.reserve(cfg, 0.04, user_id="a", user_cap=True)
    with pytest.raises(HTTPException) as e:
        limiter.reserve(cfg, 0.02, user_id="a", user_cap=True)
    assert "Your daily chat budget" in e.value.detail
    limiter.reserve(cfg, 0.04, user_id="b", user_cap=True)  # another user is unaffected
    limiter.reserve(cfg, 0.04, user_id="a", user_cap=False)  # an admin has only the global cap
