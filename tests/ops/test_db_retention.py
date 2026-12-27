"""Database retention: audit rows past their window and expired sign-in tokens are deleted."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import func, select

from librarian.accounts import audit_log, login_tokens
from librarian.config import Settings
from librarian.db import get_engine, tables
from librarian.ops import cli, schedule

NOW = datetime(2026, 12, 24, 4, 0, tzinfo=UTC)


def _count(table) -> int:  # noqa: ANN001
    with get_engine().connect() as conn:
        return int(conn.execute(select(func.count()).select_from(table)).scalar() or 0)


def _audit(days_ago: int, target: str) -> None:
    with get_engine().begin() as conn:
        conn.execute(
            tables.audit.insert().values(
                ts=NOW - timedelta(days=days_ago), user_id=None, action="login", target=target
            )
        )


def test_audit_rows_past_the_window_are_deleted_and_zero_keeps_all() -> None:
    engine = get_engine()
    _audit(400, "old")
    _audit(364, "inside")
    assert audit_log.prune(engine, 0, now=NOW) == 0
    assert audit_log.prune(engine, 365, now=NOW, dry_run=True) == 1
    assert _count(tables.audit) == 2
    assert audit_log.prune(engine, 365, now=NOW) == 1
    assert [e.target for e in audit_log.recent(engine)] == ["inside"]


def test_expired_tokens_go_a_day_later_and_the_send_limit_window_is_untouched() -> None:
    engine = get_engine()
    live = login_tokens.issue(engine, "a@example.com")
    login_tokens.issue(engine, "a@example.com", ttl=timedelta(seconds=-1))  # just expired
    login_tokens.issue(engine, "a@example.com", ttl=timedelta(days=-2))  # long expired
    used = login_tokens.issue(engine, "b@example.com")
    assert login_tokens.consume(engine, used) == "b@example.com"
    hour_ago = datetime.now(UTC) - timedelta(hours=1)
    assert login_tokens.issued_since(engine, "a@example.com", hour_ago) == 3
    assert login_tokens.prune(engine, dry_run=True) == 1
    assert login_tokens.prune(engine) == 1
    assert _count(tables.login_tokens) == 3
    assert login_tokens.consume(engine, live) == "a@example.com"
    # Two days on, everything issued above has expired for over a day, used or not.
    assert login_tokens.prune(engine, now=datetime.now(UTC) + timedelta(days=2)) == 3
    assert _count(tables.login_tokens) == 0


def test_prune_db_and_its_cli_verb(capsys: pytest.CaptureFixture[str]) -> None:
    real_now = datetime.now(UTC)
    with get_engine().begin() as conn:
        conn.execute(
            tables.audit.insert().values(
                ts=real_now - timedelta(days=500), user_id=None, action="login", target="x"
            )
        )
    login_tokens.issue(get_engine(), "a@example.com", ttl=timedelta(days=-3))
    assert cli.main(["prune-db", "--dry-run"]) == 0
    out = capsys.readouterr().out
    assert "would remove 1 rows from audit" in out
    assert "would remove 1 rows from login_tokens" in out
    assert _count(tables.audit) == 1
    assert schedule.prune_db(Settings()) == {"audit": 1, "login_tokens": 1}
    assert _count(tables.audit) == 0 and _count(tables.login_tokens) == 0
