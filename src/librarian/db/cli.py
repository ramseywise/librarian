"""`librarian db upgrade|check`. The import verbs are `librarian.courses.imports`: they need accounts."""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Callable, Sequence

from sqlalchemy import Engine
from sqlalchemy.exc import SQLAlchemyError

from librarian.log_config import configure_logging

AHEAD_OK_ENV = "LIBRARIAN_DB_AHEAD_OK"


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="librarian db", description="User-state database.")
    sub = ap.add_subparsers(dest="verb", required=True)
    sub.add_parser(
        "upgrade",
        help="apply every pending migration (idempotent); skips it when the database is ahead and LIBRARIAN_DB_AHEAD_OK=1, refuses otherwise",
    )
    sub.add_parser(
        "check", help="read-only: exit 1 if a migration is pending or the revision is unknown"
    )
    args = ap.parse_args(list(argv) if argv is not None else None)
    configure_logging()

    if args.verb == "check":
        return _check()

    from librarian.db.engine import get_engine, open_engine
    from librarian.db.migrate import MigrationStateError, pending, revisions, upgrade

    # `open_engine` does not migrate (`get_engine` upgrades a SQLite file on first use, which
    # would fail on a revision it does not know before this check could see it).
    probe = open_engine()
    try:
        pending(probe)
    except MigrationStateError:
        return _ahead(probe, revisions)
    except SQLAlchemyError:
        pass  # unreadable or not yet created: `upgrade` below reports or creates it
    finally:
        probe.dispose()
    engine = get_engine()
    upgrade(engine)
    print(f"database up to date ({engine.url.render_as_string(hide_password=True)})")
    return 0


def _ahead(engine: Engine, revisions: Callable[[Engine], tuple[list[str], list[str]]]) -> int:
    """The database is at a revision this image does not know: a rollback, or the wrong image.

    Migrations are expand-only, so the previous image can run on the newer schema. That is only
    assumed when the rollback path says so (`LIBRARIAN_DB_AHEAD_OK=1`, set by `./librarian upgrade`);
    otherwise this refuses. `db check` fails either way.
    """
    current, heads = revisions(engine)
    msg = f"database is at {', '.join(current)}; this image's head is {', '.join(heads)}"
    if os.environ.get(AHEAD_OK_ENV) == "1":
        print(f"librarian db upgrade: {msg}; {AHEAD_OK_ENV}=1, skipping the upgrade")
        return 0
    print(
        f"librarian db upgrade: {msg}. The database is ahead of this image; refusing to start. "
        f"After a deliberate rollback set {AHEAD_OK_ENV}=1 (./librarian upgrade does); "
        "otherwise deploy the newer image.",
        file=sys.stderr,
    )
    return 1


def _check() -> int:
    """0 when the database is at this build's head; 1 (and why, on stderr) when it is not."""
    from librarian.db.engine import open_engine
    from librarian.db.migrate import MigrationStateError, pending

    try:
        engine = open_engine()
    except OSError as e:  # SQLite's directory cannot be created or reached
        print(f"librarian db check: cannot read the database ({type(e).__name__})", file=sys.stderr)
        return 1
    try:
        todo = pending(engine)
    except MigrationStateError as e:
        print(f"librarian db check: {e}", file=sys.stderr)
        return 1
    except SQLAlchemyError as e:
        print(f"librarian db check: cannot read the database ({type(e).__name__})", file=sys.stderr)
        return 1
    finally:
        engine.dispose()
    if todo:
        print(f"librarian db check: {len(todo)} pending: {', '.join(todo)}", file=sys.stderr)
        return 1
    print("database is at head: nothing pending")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
