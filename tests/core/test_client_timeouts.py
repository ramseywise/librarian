"""Every model client this repo builds carries an explicit timeout.

The SDK default is 10 minutes, so a hung provider stalls a request, a batch or an eval for
that long. No test here calls a provider: each constructor is replaced by a recorder.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import anthropic
import pytest

from librarian.config import LLM_CLIENT_TIMEOUT_S, Settings, get_settings

NOTE = "---\ntitle: t\n---\n\n# T\n\nBody.\n"


class _Recorder:
    """Stands in for an Anthropic client class; remembers how it was built."""

    built: list[dict[str, Any]]

    def __init__(self, **kwargs: Any) -> None:  # noqa: ANN401
        type(self).built.append(kwargs)
        raise RuntimeError("stop: constructed, nothing to call")


@pytest.fixture()
def recorder(monkeypatch: pytest.MonkeyPatch) -> type[_Recorder]:
    _Recorder.built = []
    monkeypatch.setattr(anthropic, "Anthropic", _Recorder)
    monkeypatch.setattr(anthropic, "AsyncAnthropic", _Recorder)
    return _Recorder


@pytest.mark.unit
def test_timeout_constant_is_finite_and_below_the_sdk_default() -> None:
    assert 0 < LLM_CLIENT_TIMEOUT_S < 600


@pytest.mark.unit
def test_chat_client_has_a_timeout(recorder: type[_Recorder]) -> None:
    from librarian.agent import providers

    settings = Settings(ANTHROPIC_API_KEY="k", LIBRARIAN_CHAT_PROVIDER="anthropic")
    with pytest.raises(RuntimeError, match="stop"):
        providers.build_client(settings)
    assert recorder.built == [{"api_key": "k", "timeout": LLM_CLIENT_TIMEOUT_S}]


@pytest.mark.unit
def test_cartographer_enrich_client_has_a_timeout(recorder: type[_Recorder]) -> None:
    from librarian.tools.cartographer import enrich

    enrich._classify_session({}, {}, None, "k")  # swallows the recorder's error by design
    assert recorder.built == [{"api_key": "k", "timeout": LLM_CLIENT_TIMEOUT_S}]


@pytest.mark.unit
def test_depth_classify_client_has_a_timeout(
    recorder: type[_Recorder], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from librarian.courses.review import depth_classify

    (tmp_path / "ds" / "notes").mkdir(parents=True)
    (tmp_path / "ds" / "notes" / "01-a.md").write_text(NOTE)
    monkeypatch.setenv("COURSES_DIR", str(tmp_path))
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    get_settings.cache_clear()
    try:
        with pytest.raises(RuntimeError, match="stop"):
            depth_classify.main(["ds/notes/01-a.md", "--out", str(tmp_path / "run.jsonl")])
    finally:
        get_settings.cache_clear()
    assert recorder.built == [{"api_key": "k", "timeout": LLM_CLIENT_TIMEOUT_S}]
