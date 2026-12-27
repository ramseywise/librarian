"""The same repository and limiter checks on Postgres. Runs only when LIBRARIAN_TEST_DATABASE_URL is set.

docker run --rm -d -p 55432:5432 -e POSTGRES_PASSWORD=pw postgres:17
LIBRARIAN_TEST_DATABASE_URL=postgresql://postgres:pw@localhost:55432/postgres uv run pytest tests/db/test_postgres.py
"""

from __future__ import annotations

import os
import shutil
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from fastapi import HTTPException
from sqlalchemy import Engine, create_engine, text

from librarian import accounts
from librarian.accounts import keys, rate_limits, sessions
from librarian.api.security import ChatLimiter
from librarian.config import Settings, get_settings
from librarian.courses import attempts, progress
from librarian.db import engine as db_engine
from librarian.db import get_engine
from librarian.db.migrate import pending, upgrade
from librarian.ops import dbtools
from librarian.ops.restore import PostgresTarget
from librarian.pricing import TokenUsage
from tests.db import spend_reservation_cases as spend_cases

URL = os.environ.get("LIBRARIAN_TEST_DATABASE_URL", "")
pytestmark = pytest.mark.skipif(not URL, reason="LIBRARIAN_TEST_DATABASE_URL is not set")

TS = "2026-01-01T12:00:00+00:00"


@pytest.fixture(autouse=True)
def pg(monkeypatch: pytest.MonkeyPatch) -> Iterator[Engine]:
    url = db_engine.normalize_url(URL)
    monkeypatch.setattr(db_engine, "database_url", lambda: url)
    engine = create_engine(url)
    with engine.begin() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))
    upgrade(engine)
    upgrade(engine)  # idempotent
    yield engine
    engine.dispose()


def test_attempts_round_trip_and_dedupe(pg: Engine) -> None:
    me = accounts.ensure_owner(pg, get_settings().owner_email).id
    assert attempts.record(me, "flashcard", "m:a", "c/m", "knew", payload={"front": "F"}, ts=TS)
    assert attempts.record(me, "flashcard", "m:a", "c/m", "knew", payload={"front": "F"}, ts=TS)
    assert attempts.record(me, "mcq", "m:q:x", "c/m", "wrong", ts="2026-01-02T00:00:00+00:00")
    rows = attempts.attempts(me)
    assert [(a.kind, a.result) for a in rows] == [("flashcard", "knew"), ("mcq", "wrong")]
    assert rows[0].ts.isoformat() == TS and rows[0].payload == {"front": "F"}
    other = accounts.add_user(pg, "b@example.com").id
    assert attempts.attempts(other) == []


def test_progress_done_is_not_downgraded(pg: Engine) -> None:
    me = accounts.ensure_owner(pg, get_settings().owner_email).id
    assert progress.mark(me, "c/m/a", "done")
    assert progress.mark(me, "c/m/a", "opened")
    assert progress.mark(me, "c/m/b", "opened")
    assert {k: s for k, (s, _) in progress.lessons(me).items()} == {
        "c/m/a": "done",
        "c/m/b": "opened",
    }


def test_spend_cap_holds_across_two_engines() -> None:
    settings = Settings(  # type: ignore[call-arg]
        LIBRARIAN_CHAT_DAILY_BUDGET_USD=0.05,
        LIBRARIAN_CHAT_RATE_LIMIT=0,
        ANTHROPIC_MODEL="claude-sonnet-5-5",
    )
    a, b = ChatLimiter(create_engine(db_engine.database_url())), ChatLimiter(get_engine())
    a.record_usage(settings, TokenUsage(output=3000))
    b.record_usage(settings, TokenUsage(output=3000))
    for limiter in (a, b):
        with pytest.raises(HTTPException):
            limiter.admit(settings)
    assert ChatLimiter(create_engine(db_engine.database_url())).spent_usd() == pytest.approx(0.06)


def test_sessions_and_keys_resolve_until_revoked(pg: Engine) -> None:
    ada = accounts.add_user(pg, "ada@example.com")
    token = sessions.create_session(pg, ada.id)
    info, key = accounts.create_key(pg, "ada@example.com", scopes="read")
    for found in (sessions.resolve_session(pg, token), keys.resolve_key(pg, key)):
        assert found is not None and found.id == ada.id
    sessions.revoke_session(pg, token)
    assert keys.revoke_key(pg, info.id)
    assert sessions.resolve_session(pg, token) is None
    assert keys.resolve_key(pg, key) is None


def test_concurrent_hits_are_all_counted(pg: Engine) -> None:
    """Two workers counting the same caller at once must not both read the same total."""
    with ThreadPoolExecutor(8) as pool:
        counts = list(pool.map(lambda _: rate_limits.hit(pg, "k", 60, now=100.0).hits, range(40)))
    assert sorted(counts) == list(range(1, 41))


def test_upgrade_keeps_the_rows_of_an_older_database(pg: Engine) -> None:
    """Every release upgrades a database people already use, never an empty one."""
    with pg.begin() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))
    upgrade(pg, "0003")
    with pg.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO users (id, email, role, created_at) "
                "VALUES ('u1', 'ada@example.com', 'member', now())"
            )
        )
    assert pending(pg)
    upgrade(pg)
    assert pending(pg) == []
    token = sessions.create_session(pg, "u1")
    found = sessions.resolve_session(pg, token)
    assert found is not None and found.email == "ada@example.com"


@pytest.mark.skipif(
    not (shutil.which("pg_dump") and shutil.which("pg_restore")) and not os.environ.get("CI"),
    reason="needs pg_dump and pg_restore",
)
def test_a_dump_restores_over_a_changed_database(pg: Engine, tmp_path: Path) -> None:
    """The real tools against a real server: the other restore tests replace both with fakes."""
    base = PostgresTarget(db_engine.normalize_url(URL))
    base._admin("DROP DATABASE IF EXISTS drill", "CREATE DATABASE drill")
    url = base._url_for("drill")
    engine = create_engine(url)
    renamed = ""
    try:
        upgrade(engine)
        accounts.add_user(engine, "ada@example.com")
        saved = dbtools.dump_database(url, tmp_path / "drill.dump")
        accounts.add_user(engine, "late@example.com")
        engine.dispose()

        target = PostgresTarget(url)
        scratch = target.scratch("t1")
        target.load(tmp_path / "drill.dump", scratch)
        restored = dbtools.read_state(scratch)
        assert (restored.counts, restored.revision) == (saved.counts, saved.revision)
        renamed = target.swap(scratch, "t1")

        with engine.connect() as conn:
            emails = conn.execute(text("SELECT email FROM users")).scalars().all()
        assert "ada@example.com" in emails and "late@example.com" not in emails
    finally:
        engine.dispose()
        for name in ("drill", "drill_restore_t1", renamed):
            if name:
                base._admin(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')


@pytest.mark.parametrize("name", [n for n in dir(spend_cases) if n.startswith("check_")])
def test_spend_reservation(name: str, pg: Engine) -> None:
    """Concurrent holds, release, settle once, expiry and the user cap, on Postgres."""
    getattr(spend_cases, name)(pg)
