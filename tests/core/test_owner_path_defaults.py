"""Owner-specific paths became settings: defaults work for any user."""

from __future__ import annotations

from pathlib import Path

import pytest

from librarian.ingest import scrape_sessions
from librarian.tools.cartographer import paths


def test_telemetry_default_follows_workspace_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("CLAUDE_TELEMETRY_DIR", raising=False)
    monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))
    assert paths.hook_telemetry_dir() == paths.FALLBACK_TELEMETRY_DIR
    tele = tmp_path / "guacamayo" / ".sounding" / "telemetry"
    tele.mkdir(parents=True)
    assert paths.hook_telemetry_dir() == tele


def test_slug_reduces_for_any_user(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: Path("/Users/jane-doe")))
    assert scrape_sessions._project_name_from_slug("-Users-jane-doe-Workspace-playground") == (
        "playground"
    )
