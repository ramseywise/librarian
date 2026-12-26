"""The chat route holds its estimated cost before the call and settles or releases it after."""

from __future__ import annotations

from collections.abc import Iterator
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

import librarian.agent.loop as agent_module
import librarian.api.main as main_module
from librarian.api.security import chat_limiter
from librarian.config import get_settings
from librarian.db import get_engine, tables


@pytest.fixture(autouse=True)
def _budget(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.setenv("ANTHROPIC_MODEL", "claude-sonnet-5-5")
    monkeypatch.setenv("LIBRARIAN_CHAT_DAILY_BUDGET_USD", "5")
    monkeypatch.setenv("LIBRARIAN_CHAT_RATE_LIMIT", "0")
    get_settings.cache_clear()
    chat_limiter.reset()
    yield
    get_settings.cache_clear()


def _states() -> list[str]:
    r = tables.chat_reservations
    with get_engine().connect() as conn:
        return list(conn.execute(select(r.c.state)).scalars())


def _spent() -> float:
    with get_engine().connect() as conn:
        return float(
            conn.execute(select(func.coalesce(func.sum(tables.chat_usage.c.usd), 0))).scalar()
        )


def _model(monkeypatch: pytest.MonkeyPatch, fake_anthropic: type, *, fail: bool = False) -> None:
    turn = fake_anthropic.text_turn("hello")
    turn.usage = SimpleNamespace(
        input_tokens=1000,
        output_tokens=1000,
        cache_creation_input_tokens=0,
        cache_read_input_tokens=0,
    )
    client = fake_anthropic(turns=[turn])
    if fail:
        client.raise_on_stream = RuntimeError("provider down")
    monkeypatch.setattr(agent_module, "_client", client)


def test_a_finished_stream_settles_to_the_real_cost(
    monkeypatch: pytest.MonkeyPatch, fake_anthropic: type
) -> None:
    _model(monkeypatch, fake_anthropic)
    with TestClient(main_module.app) as client:
        assert client.post("/api/chat/stream", json={"query": "hi"}).status_code == 200
    assert _states() == ["settled"]
    assert _spent() == pytest.approx(0.012)  # 1000 in + 1000 out, not the $0.082 hold


def test_a_failed_model_call_releases_the_hold(
    monkeypatch: pytest.MonkeyPatch, fake_anthropic: type
) -> None:
    _model(monkeypatch, fake_anthropic, fail=True)
    with TestClient(main_module.app) as client:
        assert client.post("/api/chat/stream", json={"query": "hi"}).status_code == 200
    assert _states() == ["released"]
    assert _spent() == 0.0


def test_a_request_refused_after_the_hold_releases_it(
    monkeypatch: pytest.MonkeyPatch, fake_anthropic: type
) -> None:
    _model(monkeypatch, fake_anthropic)
    with TestClient(main_module.app) as client:
        resp = client.post("/api/chat/stream", json={"query": "hi", "lab": {"id": "no/such/lab"}})
    assert resp.status_code == 404
    assert _states() == ["released"]
    assert _spent() == 0.0
