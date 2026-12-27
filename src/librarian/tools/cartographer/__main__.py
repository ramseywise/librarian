"""CLI entry point for the cartographer agent.

Usage:
    uv run cartographer --dry-run          # Extract stats only (JSON → stdout)
    uv run cartographer                    # HTML report from session notes (+ JSONL if present)
    uv run cartographer --cron             # Weekly corpus sweep → data/cron/latest.json
    uv run cartographer --migrate          # Convert JSONL sessions → skeleton session notes
    uv run cartographer --compare          # Diff JSONL vs session notes by date
    uv run cartographer --enrich           # Backfill cost + facet data into session note frontmatter
    uv run cartographer --facts            # Daily: derive session notes, refresh data/sessions.db
"""

from __future__ import annotations

import sys

from librarian.config import get_settings
from librarian.log_config import configure_logging


def main() -> None:
    configure_logging()
    """Route to the appropriate cartographer subcommand."""
    if "--cron" in sys.argv:
        sys.argv.remove("--cron")
        from librarian.tools.cartographer.cron import run_cron

        run_cron()

    elif "--migrate" in sys.argv:
        sys.argv.remove("--migrate")
        _run_migrate()

    elif "--compare" in sys.argv:
        sys.argv.remove("--compare")
        _run_compare()

    elif "--enrich" in sys.argv:
        sys.argv.remove("--enrich")
        _run_enrich()

    elif "--facts" in sys.argv:
        sys.argv.remove("--facts")
        _run_facts()

    else:
        from librarian.tools.cartographer.session_parser import main as parser_main

        parser_main()


def _run_migrate() -> None:
    """Convert existing JSONL sessions into skeleton session notes."""
    import argparse
    import json
    from pathlib import Path

    from librarian.tools.cartographer.automated import exclude_automated
    from librarian.tools.cartographer.migrate import migrate_jsonl_to_notes
    from librarian.tools.cartographer.session_parser import iter_sessions

    p = argparse.ArgumentParser(description="Migrate JSONL sessions to session notes")
    p.add_argument("--projects-dir", default="~/.claude/projects")
    p.add_argument("--sessions-dir", default="~/.claude/sessions")
    args = p.parse_args()

    projects_dir = Path(args.projects_dir).expanduser()
    sessions_dir = Path(args.sessions_dir).expanduser()

    # Load facets for qualitative enrichment
    facets_dir = Path.home() / ".claude" / "usage-data" / "facets"
    facets: dict = {}
    if facets_dir.exists():
        for fp in facets_dir.glob("*.json"):
            try:
                data = json.loads(fp.read_text(encoding="utf-8"))
                sid = data.get("session_id") or fp.stem
                facets[sid] = data
            except Exception:
                pass
    if facets:
        print(f"Loaded {len(facets)} facets for enrichment.")

    sessions = exclude_automated(iter_sessions(projects_dir))
    if not sessions:
        print("No JSONL sessions found.", file=sys.stderr)
        sys.exit(1)

    created = migrate_jsonl_to_notes(sessions, sessions_dir, facets=facets or None)
    print(f"Created {len(created)} skeleton note(s):")
    for path in created:
        print(f"  {path}")


def _run_compare() -> None:
    """Diff JSONL sessions against session notes by date."""
    import argparse
    from pathlib import Path

    from librarian.tools.cartographer.automated import exclude_automated
    from librarian.tools.cartographer.migrate import compare_sources
    from librarian.tools.cartographer.session_parser import iter_sessions, parse_session_notes

    p = argparse.ArgumentParser(description="Compare JSONL vs session notes")
    p.add_argument("--projects-dir", default="~/.claude/projects")
    p.add_argument("--sessions-dir", default=".claude/sessions")
    p.add_argument("--output", default=None, help="Write report to file (default: stdout)")
    args = p.parse_args()

    projects_dir = Path(args.projects_dir).expanduser()
    sessions_dir = Path(args.sessions_dir).expanduser()

    sessions = exclude_automated(iter_sessions(projects_dir))
    notes = parse_session_notes(sessions_dir)

    if not sessions and not notes:
        print("No data found in either source.", file=sys.stderr)
        sys.exit(1)

    report = compare_sources(sessions, notes)

    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(report, encoding="utf-8")
        print(f"Comparison written to {out}")
    else:
        print(report)


def _run_enrich() -> None:
    """Backfill cost + facet data into session note frontmatter."""
    import argparse
    from pathlib import Path

    from librarian.tools.cartographer.enrich import run_enrich

    p = argparse.ArgumentParser(description="Enrich session notes with cost + facet data")
    p.add_argument(
        "--dirs",
        nargs="*",
        default=None,
        help="Directories to scan (default: ~/.claude/sessions and librarian/raw/sessions)",
    )
    args = p.parse_args()

    scan_dirs = [Path(d).expanduser() for d in args.dirs] if args.dirs else None
    run_enrich(scan_dirs)


def _run_facts() -> None:
    """Refresh the session fact table.

    Capture is cheap and needs no API key, so this is the piece that runs daily —
    local JSONL rotates out in roughly five days, and anything not captured before
    then is gone for good.

    This is the whole of librarian's part. Findings, verdicts, git and PR facts and the
    dashboard are derived from the store and belong to guacamayo (`uv run telemetry
    --facts` there), which reads this store.
    """
    import argparse
    from datetime import UTC, datetime, timedelta
    from pathlib import Path

    from librarian.tools.cartographer.cron import EmptyInputError
    from librarian.tools.cartographer.factstore import from_jsonl, from_notes, read_all, upsert

    repo_root = get_settings().root
    p = argparse.ArgumentParser(description="Refresh the session fact table")
    p.add_argument("--store", default=str(repo_root / "data" / "sessions.db"))
    p.add_argument("--projects-dir", default="~/.claude/projects")
    p.add_argument("--notes-dir", default=str(repo_root / "data" / "raw" / "sessions"))
    p.add_argument(
        "--no-derive",
        action="store_true",
        help="Skip deriving session notes from JSONL; only re-read what is already in --notes-dir",
    )
    p.add_argument(
        "--since",
        default=(datetime.now(UTC) - timedelta(days=30)).date().isoformat(),
        help=(
            "Only derive notes for sessions starting on or after this YYYY-MM-DD. "
            "Defaults to a 30-day window so a first run does not backfill the "
            "whole JSONL archive; pass an older date to widen it"
        ),
    )
    p.add_argument("--stale-days", type=int, default=3)
    p.add_argument(
        "--backfill-automated",
        action="store_true",
        help=(
            "One-off: fill sessions.automated_kind on existing rows from project and "
            "surface, then exit. Idempotent; deletes nothing"
        ),
    )
    args = p.parse_args()

    store = Path(args.store).expanduser()

    if args.backfill_automated:
        from librarian.tools.cartographer.factstore import backfill_automated_kind

        print(f"automated_kind backfill -> {store}: {backfill_automated_kind(store)}")
        return

    # Derive notes BEFORE from_notes reads them. Nothing else writes to notes_dir on a
    # schedule, so without this the directory stays empty and from_notes contributes
    # zero rows — which is how it sat for weeks (#60).
    notes_dir = Path(args.notes_dir).expanduser()
    if not args.no_derive:
        from librarian.tools.cartographer.automated import exclude_automated
        from librarian.tools.cartographer.migrate import derive_notes
        from librarian.tools.cartographer.session_parser import iter_sessions

        projects_dir = Path(args.projects_dir).expanduser()
        sessions = iter_sessions(projects_dir)
        if not sessions:
            # Fail loud. Continuing here would upsert an empty fact table and exit 0,
            # which is byte-for-byte how a healthy run looks from the outside (#60).
            exc = EmptyInputError(
                f"no JSONL sessions found in {projects_dir} — refusing to run on empty input"
            )
            print(f"FATAL: {exc}", file=sys.stderr)
            raise SystemExit(1) from exc
        derived = derive_notes(exclude_automated(sessions), notes_dir, since=args.since)
        print(f"Derived {len(derived)} new session note(s) -> {notes_dir}")

    rows = from_notes(notes_dir)
    rows += from_jsonl(Path(args.projects_dir).expanduser())
    written = upsert(rows, store)
    print(f"Fact table: {written} rows upserted -> {store}")

    # Staleness guard: the newest row aging past --stale-days means capture is not
    # keeping up with the ~5-day JSONL retention window, i.e. history is being lost.
    stored = read_all(store)
    newest = max((r["date"] for r in stored), default="")
    if newest:
        age = (datetime.now(UTC).date() - datetime.fromisoformat(newest).date()).days
        if age > args.stale_days:
            print(
                f"WARNING: newest fact row is {age} days old ({newest}). "
                f"Local JSONL rotates in ~5 days — sessions may already be lost. "
                f"Check the scheduled --facts run.",
                file=sys.stderr,
            )


if __name__ == "__main__":
    main()
