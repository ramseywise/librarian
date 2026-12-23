"""The Codemap Query API: token required when set, loopback-only when not, bounded `limit`."""

from __future__ import annotations

from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from librarian.tools.codemap import api, client
from librarian.tools.codemap import db as codemap_db

pytestmark = pytest.mark.unit

ROUTES = [
    "/api/repos",
    "/api/symbols/find?name=x",
    "/api/files/r/a.py/symbols",
    "/api/references?symbol_or_path=x",
    "/api/callers?symbol_name=x",
    "/api/symbols/semantic_search?query=x",
    "/api/repo_map?repo=r",
]


@pytest.fixture(autouse=True)
def _index(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(codemap_db, "DB_PATH", tmp_path / "idx.duckdb")
    codemap_db.get_con().close()
    monkeypatch.delenv(api.TOKEN_ENV, raising=False)


def _http(host: str) -> TestClient:
    return TestClient(api.app, client=(host, 5000))


@pytest.mark.parametrize("path", ROUTES)
def test_without_a_token_only_loopback_is_served(path: str) -> None:
    assert _http("203.0.113.7").get(path).status_code == 401
    assert _http("127.0.0.1").get(path).status_code != 401
    assert _http("::1").get(path).status_code != 401


@pytest.mark.parametrize("path", ROUTES)
def test_with_a_token_every_route_wants_it(path: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(api.TOKEN_ENV, "s3cret")
    for host in ("127.0.0.1", "203.0.113.7"):
        http = _http(host)
        assert http.get(path).status_code == 401
        assert http.get(path, headers={"Authorization": "Bearer wrong"}).status_code == 401
        assert http.get(path, headers={"Authorization": "Basic s3cret"}).status_code == 401
        assert http.get(path, headers={"Authorization": "Bearer s3cret"}).status_code != 401


def test_the_token_is_compared_in_constant_time(monkeypatch: pytest.MonkeyPatch) -> None:
    import hmac

    seen: list[tuple[bytes, bytes]] = []
    real = hmac.compare_digest
    monkeypatch.setattr(
        api.hmac, "compare_digest", lambda a, b: (seen.append((a, b)), real(a, b))[1]
    )
    monkeypatch.setenv(api.TOKEN_ENV, "s3cret")
    _http("127.0.0.1").get("/api/repos", headers={"Authorization": "Bearer nope"})
    assert seen == [(b"nope", b"s3cret")]


def test_a_non_loopback_bind_without_a_token_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    import uvicorn

    ran: list[str] = []
    monkeypatch.setattr(uvicorn, "run", lambda app, host, port: ran.append(host))
    monkeypatch.setenv("CODEMAP_API_HOST", "0.0.0.0")
    with pytest.raises(SystemExit) as exc:
        api._run()
    assert exc.value.code == 1 and ran == []
    monkeypatch.setenv(api.TOKEN_ENV, "s3cret")
    api._run()
    monkeypatch.delenv(api.TOKEN_ENV)
    monkeypatch.setenv("CODEMAP_API_HOST", "127.0.0.1")
    api._run()
    assert ran == ["0.0.0.0", "127.0.0.1"]


def test_limits_are_bounded() -> None:
    http = _http("127.0.0.1")
    assert http.get("/api/symbols/find?name=x&limit=100000").status_code == 422
    assert http.get("/api/symbols/find?name=x&limit=0").status_code == 422
    assert http.get("/api/repo_map?repo=r&limit=100000").status_code == 422
    assert http.get("/api/symbols/semantic_search?query=" + "x" * 501).status_code == 422
    assert http.get("/api/symbols/find?name=x&limit=200").status_code == 200


def test_the_client_sends_the_token(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json=[])

    monkeypatch.setattr(client, "transport", httpx.MockTransport(handler))
    client.list_repos()
    monkeypatch.setenv(api.TOKEN_ENV, "s3cret")
    client.list_repos()
    assert "authorization" not in seen[0].headers
    assert seen[1].headers["authorization"] == "Bearer s3cret"
