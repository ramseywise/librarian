"""Execution boundaries of the API: per-user limits on routes that burn CPU, money or a process,
and the request-body ceiling that applies to every route."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

import librarian.api.main as main_module
from librarian.api import security
from librarian.api.routers import voice as voice_router
from librarian.api.security import BodyLimitMiddleware
from librarian.config import get_settings


@pytest.fixture(autouse=True)
def _fresh(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.setenv("LIBRARIAN_API_TOKEN", "")
    monkeypatch.setenv("LIBRARIAN_COMPUTE_RATE_LIMIT", "2")
    monkeypatch.setenv("LIBRARIAN_UMAP_RATE_LIMIT", "1")
    monkeypatch.setenv("LIBRARIAN_WRITE_RATE_LIMIT", "2")
    get_settings.cache_clear()
    yield
    monkeypatch.undo()
    get_settings.cache_clear()


@pytest.fixture()
def client() -> Iterator[TestClient]:
    with TestClient(main_module.app) as c:
        yield c


def test_course_search_q_is_bounded(client: TestClient) -> None:
    assert client.get("/api/courses/search", params={"q": "x" * 201}).status_code == 422
    assert client.get("/api/courses/search", params={"q": "x" * 200}).status_code == 200


def test_course_search_is_limited_per_user(client: TestClient) -> None:
    assert [
        client.get("/api/courses/search", params={"q": "rag"}).status_code for _ in range(2)
    ] == [
        200,
        200,
    ]
    blocked = client.get("/api/courses/search", params={"q": "rag"})
    assert blocked.status_code == 429
    assert int(blocked.headers["retry-after"]) >= 1


def test_lab_runs_are_limited_even_while_dev_runs_are_off(client: TestClient) -> None:
    body = {"lab": "nope", "mode": "run", "files": {}}
    assert client.post("/api/courses/lab-runs", json=body).status_code == 404  # runs are off
    assert client.post("/api/courses/lab-runs", json=body).status_code == 429  # umap limit is 1


def test_slide_builds_are_limited(client: TestClient) -> None:
    first = client.post("/api/courses/slides/gen-ai/01-rag/build")
    assert first.status_code != 429
    assert client.post("/api/courses/slides/gen-ai/01-rag/build").status_code == 429


def test_citation_checks_are_limited(client: TestClient) -> None:
    body = {"citations": []}
    codes = [client.post("/api/chat/citations/check", json=body).status_code for _ in range(3)]
    assert codes[-1] == 429 and 429 not in codes[:2]


def test_voice_session_is_limited_and_bad_json_is_a_400(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    from fastapi.responses import JSONResponse

    async def fake_forward(*_a: object, **_k: object) -> JSONResponse:
        return JSONResponse({"ok": True})

    monkeypatch.setattr(voice_router, "_forward", fake_forward)
    headers = {"host": "localhost"}
    bad = client.post("/api/voice/session", content=b"{not json", headers=headers)
    assert bad.status_code == 400  # the first hit of the limit's one
    assert client.post("/api/voice/session", json={}, headers=headers).status_code == 429
    # The offer routes carry no billing of their own, but a body that is not JSON is still a 400.
    assert (
        client.post("/api/voice/session/s1/offer", content=b"\xff", headers=headers).status_code
        == 400
    )


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("POST", "/api/courses/flashcard-results"),
        ("POST", "/api/courses/quiz-results"),
        ("POST", "/api/courses/quiz-reveal"),
        ("POST", "/api/courses/drill-results"),
        ("POST", "/api/courses/progress"),
        ("POST", "/api/learning/events"),
        ("POST", "/api/learning/reconcile"),
        ("POST", "/api/intake/profile"),
        ("POST", "/api/intake/answers"),
        ("PUT", "/api/placement/python"),
    ],
)
def test_study_writes_are_limited_per_user(client: TestClient, method: str, path: str) -> None:
    # The limit is checked before the body, so an empty body (a 422) still counts as a call.
    codes = [client.request(method, path, json={}).status_code for _ in range(3)]
    assert codes[-1] == 429 and 429 not in codes[:2]


def test_study_write_groups_do_not_share_a_budget(client: TestClient) -> None:
    for _ in range(3):
        client.post("/api/courses/progress", json={})
    assert client.post("/api/courses/progress", json={}).status_code == 429
    assert client.post("/api/learning/events", json={}).status_code != 429


def test_voice_signalling_is_limited(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    from fastapi.responses import JSONResponse

    async def fake_forward(*_a: object, **_k: object) -> JSONResponse:
        return JSONResponse({"ok": True})

    monkeypatch.setattr(voice_router, "_forward", fake_forward)
    headers = {"host": "localhost"}
    offer = client.post("/api/voice/session/s1/offer", json={}, headers=headers)
    ice = client.patch("/api/voice/session/s1/offer", json={}, headers=headers)
    assert (offer.status_code, ice.status_code) == (200, 200)  # one budget for both
    assert client.patch("/api/voice/session/s1/offer", json={}, headers=headers).status_code == 429
    # Ending a session is never refused.
    assert client.delete("/api/voice/session/s1", headers=headers).status_code == 200


def test_a_body_over_the_ceiling_is_a_413() -> None:
    app = FastAPI()
    app.add_middleware(BodyLimitMiddleware, max_bytes=1024)

    @app.post("/echo")
    async def echo(request: Request) -> dict[str, int]:
        return {"n": len(await request.body())}

    client = TestClient(app)
    big = b"x" * 2048
    assert client.post("/echo", content=big).status_code == 413  # by Content-Length

    def chunks() -> Iterator[bytes]:  # no Content-Length: counted as it arrives
        yield big[:1024]
        yield big[1024:]

    assert client.post("/echo", content=chunks()).status_code == 413
    ok = client.post("/echo", content=b"x" * 1024)
    assert (ok.status_code, ok.json()) == (200, {"n": 1024})


def test_the_default_ceiling_is_set_and_the_middleware_is_installed() -> None:
    assert security.MAX_REQUEST_BYTES == 16 * 1024 * 1024
    installed = [m.cls for m in main_module.app.user_middleware]
    assert BodyLimitMiddleware in installed
