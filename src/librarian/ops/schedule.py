"""`ops schedule`: the loop the compose `backup` service runs, one backup a day at a fixed UTC time.

The same slot prunes feedback rows past `LIBRARIAN_FEEDBACK_RETENTION_DAYS`, audit rows past
`LIBRARIAN_AUDIT_RETENTION_DAYS` and sign-in tokens that expired over a day ago (`prune_db`)."""

from __future__ import annotations

import time
from collections.abc import Callable
from datetime import UTC, datetime, timedelta

from librarian.accounts import audit_log, login_tokens
from librarian.config import Settings
from librarian.db import get_engine
from librarian.feedback import prune
from librarian.log_config import get_logger
from librarian.ops.alert import ping_success
from librarian.ops.backup import run_backup
from librarian.ops.runner import run_with_alert

log = get_logger(__name__)


def next_run(now: datetime, at: str) -> datetime:
    """The next `HH:MM` UTC strictly after `now`."""
    hour, minute = (int(p) for p in at.split(":"))
    candidate = now.astimezone(UTC).replace(hour=hour, minute=minute, second=0, microsecond=0)
    return candidate if candidate > now else candidate + timedelta(days=1)


def prune_db(settings: Settings, *, dry_run: bool = False) -> dict[str, int]:
    """Delete audit rows past their window and long-expired sign-in tokens; rows removed per table."""
    engine = get_engine()
    return {
        "audit": audit_log.prune(engine, settings.audit_retention_days, dry_run=dry_run),
        "login_tokens": login_tokens.prune(engine, dry_run=dry_run),
    }


def loop(
    settings: Settings,
    *,
    once: bool = False,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> None:
    """Sleep to the next slot, back up, repeat. A failed backup alerts and the loop carries on; one that
    succeeded pings the dead-man monitor when `LIBRARIAN_BACKUP_PING_URL` is set."""
    while True:
        due = next_run(clock(), settings.backup_at)
        wait = (due - clock()).total_seconds()
        log.info("ops.schedule.wait", next=due.isoformat(), seconds=round(wait))
        sleep(max(wait, 0.0))
        if run_with_alert(settings, "backup", lambda: run_backup(settings)) is not None:
            ping_success(settings)
        # Retention: feedback rows older than the window go after the day's backup has them.
        run_with_alert(
            settings,
            "feedback-prune",
            lambda: prune(get_engine(), settings.feedback_retention_days),
        )
        run_with_alert(settings, "db-prune", lambda: prune_db(settings))
        if once:
            return
