"""
Pre-ingest linter for data/raw/ filename conventions.

Convention: YYYY-MM-DD-lowercase-slug.md
Exempted dirs: data/raw/claude-docs/, data/raw/repos/ (mirror external structure, not user-dropped),
data/raw/feedback/ (generated, named by date only)
"""

import re
import sys
from pathlib import Path

from librarian.config import get_settings

ROOT = get_settings().raw_dir

# Dirs that are scraper output or mirror external structure — not user-dropped files
EXEMPT_PREFIXES = {
    "claude-docs",
    "repos",
    "agent-skills",
    "claude-skills",
    "sessions",
    "feedback",  # written by `librarian feedback export`, named by date only
}

# Standard user-drop convention: 2026-07-05-my-page.md
DATE_SLUG_RE = re.compile(
    r"^\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])-[a-z0-9][a-z0-9-]*\.md$"
)


def check_dir(subdir: Path, errors: list, warnings: list) -> None:
    for f in sorted(subdir.rglob("*.md")):
        rel = f.relative_to(ROOT)
        name = f.name

        if DATE_SLUG_RE.match(name):
            continue
        # Distinguish clearly wrong vs close-but-not-quite
        has_date = re.match(r"^\d{4}-\d{2}-\d{2}", name)
        if has_date:
            warnings.append((rel, "has date prefix but slug contains uppercase or spaces"))
        else:
            errors.append((rel, "missing YYYY-MM-DD- date prefix"))


def main(argv: list[str] | None = None) -> int:
    """Check data/raw/ filenames. Takes no options; argv is accepted for the CLI."""
    if not ROOT.exists():
        # A clone has no raw tree (it is not in git), so there is nothing to check yet.
        print(
            f"no raw tree at {ROOT}: nothing to check. To add a first source, create "
            "a folder for its type under it (e.g. articles/) and save the file there as "
            "YYYY-MM-DD-lowercase-slug.md"
        )
        return 0

    errors: list = []
    warnings: list = []

    for subdir in sorted(ROOT.iterdir()):
        if not subdir.is_dir():
            continue
        if subdir.name in EXEMPT_PREFIXES:
            continue
        check_dir(subdir, errors, warnings)

    if errors:
        print(f"\n{'─' * 60}")
        print(f"ERRORS ({len(errors)}) — files that will create malformed manifest entries:")
        for path, reason in errors:
            print(f"  ✗ raw/{path}  [{reason}]")

    if warnings:
        print(f"\n{'─' * 60}")
        print(f"WARNINGS ({len(warnings)}) — fixable but won't block ingest:")
        for path, reason in warnings:
            print(f"  ⚠ raw/{path}  [{reason}]")

    if not errors and not warnings:
        print("✓ All raw/ filenames conform to YYYY-MM-DD-slug convention.")
        return 0

    if errors:
        print(f"\n{'─' * 60}")
        print(
            "Rename these files before running /ingest, or they will be ingested with malformed manifest keys."
        )
        print("Convention: YYYY-MM-DD-lowercase-slug.md  (no uppercase, no spaces, no underscores)")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
