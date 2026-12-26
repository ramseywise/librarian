"""docker/entrypoint.sh when the database is ahead of the image (a rollback after a migration)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine

from librarian.db.migrate import upgrade

ROOT = Path(__file__).resolve().parents[2]
ENTRYPOINT = ROOT / "docker" / "entrypoint.sh"

# Stands in for the `librarian` binary: the real db verbs, a no-op config check, and an API
# that only prints that it started.
SHIM = """#!/bin/sh
case "$1 $2" in
  "api --check") exit 0 ;;
  "db upgrade"|"db check") exec "{python}" -m librarian.db.cli "$2" ;;
  "api "*) echo API-STARTED; exit 0 ;;
esac
exit 64
"""


@pytest.fixture
def ahead_db(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    url = f"sqlite:///{tmp_path / 'state.sqlite3'}"
    engine = create_engine(url)
    upgrade(engine)
    with engine.begin() as conn:  # a revision only a newer image ships
        conn.exec_driver_sql("UPDATE alembic_version SET version_num = '9999'")
    engine.dispose()
    monkeypatch.setenv("DATABASE_URL", url)
    return url


def _env(tmp_path: Path, url: str, flag: bool) -> dict[str, str]:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    shim = bin_dir / "librarian"
    shim.write_text(SHIM.format(python=sys.executable))
    shim.chmod(0o755)
    env = {k: v for k, v in os.environ.items() if k != "LIBRARIAN_DB_AHEAD_OK"}
    env |= {"PATH": f"{bin_dir}{os.pathsep}{env['PATH']}", "DATABASE_URL": url}
    if flag:
        env["LIBRARIAN_DB_AHEAD_OK"] = "1"
    return env


def _run(env: dict[str, str], *cmd: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, env=env, check=False)


def _entrypoint(tmp_path: Path, url: str, flag: bool) -> subprocess.CompletedProcess[str]:
    env = _env(tmp_path, url, flag)
    return _run(env, "sh", str(ENTRYPOINT), "librarian", "api")


def test_rolled_back_image_starts_on_a_newer_database_only_when_told_to(
    tmp_path: Path, ahead_db: str
) -> None:
    ok = _entrypoint(tmp_path, ahead_db, flag=True)
    assert ok.returncode == 0 and "API-STARTED" in ok.stdout
    assert "9999" in ok.stdout and "skipping the upgrade" in ok.stdout  # names both revisions

    refused = _entrypoint(tmp_path, ahead_db, flag=False)
    assert refused.returncode != 0 and "API-STARTED" not in refused.stdout
    assert "ahead of this image" in refused.stderr and "9999" in refused.stderr

    # Either way the read-only check still fails, and nothing was migrated or rewritten.
    for flag in (True, False):
        check = _run(_env(tmp_path, ahead_db, flag), "librarian", "db", "check")
        assert check.returncode == 1 and "unknown revision" in check.stderr
    engine = create_engine(ahead_db)
    with engine.connect() as conn:
        assert conn.exec_driver_sql("SELECT version_num FROM alembic_version").scalar() == "9999"
    engine.dispose()
