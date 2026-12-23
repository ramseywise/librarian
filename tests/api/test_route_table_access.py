"""Walks the app's real route table and checks who may call each route.

A new route that nobody protects fails here without anyone having to remember to add a test:

- every route that is not in the explicit public list refuses an anonymous caller (401) once a
  token is configured;
- every `/api/admin/*` route refuses a signed-in non-admin (403);
- a read-only key is refused (403) on every non-public route whose method is not safe.

The HTTP routes come from the OpenAPI schema, which FastAPI builds from the same routes the app
serves; WebSocket, `/mcp`, `/metrics` and the static mount are not in the schema, so they are
listed from `app.routes` and asserted on by hand. A route kind this file does not know is a
failure too.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from starlette.routing import Mount, Route
from starlette.websockets import WebSocketDisconnect

import librarian.api.main as main_module
from librarian import accounts
from librarian.api import security
from librarian.api.security import chat_limiter
from librarian.config import get_settings
from librarian.db import get_engine

TOKEN = "route-table-token-0123456789abcdef"
SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}
METHODS = {"get", "post", "put", "patch", "delete"}

# The only HTTP routes an anonymous caller may reach (and `/auth/*`: the login flow).
# Spelled out here, not read from `security`, so widening `security.PUBLIC_PATHS` fails a test.
PUBLIC_EXACT = {
    "/healthz",
    "/readyz",
    "/api/auth/config",
    "/api/legal/third-party",
    "/admin/reload",
}
PUBLIC_PREFIX = "/auth/"


@pytest.fixture(autouse=True)
def _fresh(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.setenv("LIBRARIAN_API_TOKEN", TOKEN)
    monkeypatch.setenv("LIBRARIAN_OWNER_EMAIL", "owner@example.com")
    monkeypatch.setenv("LIBRARIAN_COMPUTE_RATE_LIMIT", "0")  # the walk is not a limit test
    monkeypatch.setenv("LIBRARIAN_UMAP_RATE_LIMIT", "0")
    get_settings.cache_clear()
    chat_limiter.reset()
    yield
    monkeypatch.undo()
    get_settings.cache_clear()
    chat_limiter.reset()


@pytest.fixture()
def client() -> Iterator[TestClient]:
    with TestClient(main_module.app) as c:
        yield c


def _is_public(path: str) -> bool:
    return path in PUBLIC_EXACT or path.startswith(PUBLIC_PREFIX)


def _operations() -> list[tuple[str, str]]:
    """(METHOD, path) of every HTTP operation in the app, `{param}` filled with a placeholder."""
    paths = main_module.app.openapi()["paths"]
    ops = [
        (method.upper(), re.sub(r"\{[^}]+\}", "x", path))
        for path, item in paths.items()
        for method in item
        if method in METHODS
    ]
    return sorted(ops)


OPERATIONS = _operations()
PROTECTED = [(m, p) for m, p in OPERATIONS if not _is_public(p)]
ADMIN = [(m, p) for m, p in OPERATIONS if p.startswith("/api/admin/")]
WRITES = [(m, p) for m, p in PROTECTED if m not in SAFE_METHODS]


def _member(email: str, scopes: str) -> dict[str, str]:
    engine = get_engine()
    accounts.add_user(engine, email, name=email.split("@")[0])
    return {"Authorization": f"Bearer {accounts.create_key(engine, email, scopes=scopes)[1]}"}


def _id(op: tuple[str, str]) -> str:
    return f"{op[0]} {op[1]}"


# ── the table itself ───────────────────────────────────────────────────────


def test_the_walk_sees_the_routes_it_should() -> None:
    assert len(OPERATIONS) > 60, "the OpenAPI walk found too few routes to be the whole table"
    assert len(ADMIN) >= 8 and len(WRITES) >= 15
    assert {p for _, p in OPERATIONS if _is_public(p)} >= {"/healthz", "/readyz"}


def test_the_public_list_here_matches_the_one_the_app_enforces() -> None:
    assert set(security.PUBLIC_PATHS) == PUBLIC_EXACT
    assert tuple(security.PUBLIC_PREFIXES) == (PUBLIC_PREFIX,)


def test_the_only_routes_outside_fastapi_are_the_ones_this_file_knows() -> None:
    """`/mcp`, `/metrics` and the UI mount are handled below; anything else must be added there."""
    from fastapi.routing import APIWebSocketRoute

    seen: set[tuple[str, str]] = set()
    for r in main_module.app.routes:
        if isinstance(r, APIRoute | APIWebSocketRoute):
            continue
        if isinstance(r, Route):
            seen.add(("Route", r.path))
        elif isinstance(r, Mount):
            seen.add(("Mount", r.path))
        else:
            assert type(r).__name__ == "_IncludedRouter", f"unknown route kind {type(r).__name__}"
    # The UI is mounted only when the bundle has been built (main.py), which the CI test job
    # does not do; so the mount is allowed, not required.
    assert seen - {("Mount", "")} == {("Route", "/mcp"), ("Route", "/metrics")}
    assert (("Mount", "") in seen) == main_module._web_dir.is_dir()


def test_there_is_exactly_one_websocket_route_and_it_is_the_one_tested_here() -> None:
    root = Path(security.__file__).parent
    found = [
        f"{p.relative_to(root)}:{n}"
        for p in root.rglob("*.py")
        for n, line in enumerate(p.read_text().splitlines(), 1)
        if re.search(r"@\w+\.websocket\(", line)
    ]
    assert len(found) == 1, f"new WebSocket route(s) need a test in this file: {found}"


# ── anonymous callers ──────────────────────────────────────────────────────


@pytest.mark.parametrize("op", PROTECTED, ids=_id)
def test_a_protected_route_refuses_an_anonymous_caller(
    client: TestClient, op: tuple[str, str]
) -> None:
    method, path = op
    resp = client.request(method, path)
    assert resp.status_code == 401, f"{method} {path} answered {resp.status_code} to no credential"


@pytest.mark.parametrize("op", PROTECTED, ids=_id)
def test_a_protected_route_refuses_a_wrong_token(client: TestClient, op: tuple[str, str]) -> None:
    method, path = op
    resp = client.request(method, path, headers={"Authorization": "Bearer lk_not-a-real-key"})
    assert resp.status_code == 401, f"{method} {path} answered {resp.status_code} to a bad key"


def test_the_mcp_endpoint_refuses_an_anonymous_caller(client: TestClient) -> None:
    assert client.post("/mcp", json={}).status_code == 401
    assert client.post("/mcp", json={}, headers={"Authorization": "Bearer nope"}).status_code == 401


def test_metrics_is_closed_unless_it_has_its_own_token(client: TestClient) -> None:
    assert client.get("/metrics").status_code == 404  # no LIBRARIAN_METRICS_TOKEN: off
    assert client.get("/metrics", headers={"Authorization": f"Bearer {TOKEN}"}).status_code == 404


def test_the_websocket_refuses_an_anonymous_caller(client: TestClient) -> None:
    with pytest.raises(WebSocketDisconnect), client.websocket_connect("/ws"):
        pass


def test_the_public_routes_that_write_check_for_themselves(client: TestClient) -> None:
    """`/admin/reload` is public to the app-level check because it verifies a signature itself."""
    assert client.post("/admin/reload").status_code in {401, 403, 404, 503}


# ── admin routes ───────────────────────────────────────────────────────────


@pytest.mark.parametrize("op", ADMIN, ids=_id)
def test_an_admin_route_refuses_a_member(client: TestClient, op: tuple[str, str]) -> None:
    method, path = op
    headers = _member("member@example.com", "read write")
    resp = client.request(method, path, headers=headers)
    assert resp.status_code == 403, f"{method} {path} answered {resp.status_code} to a member"
    assert "Admins only" in resp.text


def test_the_owner_token_is_let_through_an_admin_route(client: TestClient) -> None:
    resp = client.get("/api/admin/users", headers={"Authorization": f"Bearer {TOKEN}"})
    assert resp.status_code == 200


# ── read-only keys ─────────────────────────────────────────────────────────


@pytest.mark.parametrize("op", WRITES, ids=_id)
def test_a_read_only_key_is_refused_on_every_write(client: TestClient, op: tuple[str, str]) -> None:
    method, path = op
    headers = _member("reader@example.com", "read")
    resp = client.request(method, path, headers=headers)
    assert resp.status_code == 403, f"{method} {path} answered {resp.status_code} to a read key"
    assert "read-only" in resp.text.lower()


def test_a_read_only_key_still_reads(client: TestClient) -> None:
    headers = _member("reader@example.com", "read")
    assert client.get("/api/me", headers=headers).status_code == 200
