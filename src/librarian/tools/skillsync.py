#!/usr/bin/env python3
"""Render the reading-pipeline skills from templates, so their shared wording is maintained once.

    uv run python -m librarian.tools.skillsync check      exit 1 if a copy differs from its render
    uv run python -m librarian.tools.skillsync sync       write every copy from its template

The templates are `.claude/skills/_shared/<skill>.md` (Claude Code only loads `<name>/SKILL.md`,
so the `_shared` folder is invisible to it). `{{NAME}}` is replaced from the `VARS` table below.
The rendered `SKILL.md` carries a "generated" line. Edit the template, never a copy.
Standard library only.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SHARED = ".claude/skills/_shared"
SKILLS = ("chapter", "papers", "readings", "curriculum")

_VAR = re.compile(r"\{\{([A-Z_]+)\}\}")

# The text that changes with where the course and its PDFs live. Everything else in a skill is shared text.
_WHERE = """\
## Where commands run

Run everything from the librarian repo root. `scripts/papers/` holds the reading pipeline (`potw.py`, the ledger,
`extract.py`, `figures.py`, `citegraph.py`) and the extractions. The notes, `references.md` and `README.md` are
edited in place under `data/courses/`; there is no other copy to import from.

- **Paths.** A ledger `note` path (`ai-engineering/02-context-engineering/notes/05-x.md`) is relative to
  `data/courses/`. A `local_pdf` path (`<home>/sources/<file>.pdf`) is relative to the PDF library,
  `PAPERS_PDF_DIR` (default `COURSE_SOURCES_DIR`), which keeps the `<home>/sources/` layout; `potw.py where` and
  `extract.py next` print the full path. A "home's `sources/`" below means that folder in the PDF library.
- **Figures** derived from a PDF have no licence to share: they go to the private tree,
  `data/courses/private/<home>/assets/sources/images/`, never to a tracked path.
- **The `source-reader` agent** reads the PDF and writes `scripts/papers/extractions/<key>.json` itself.
"""

_WHERE_READINGS = """\
## Where commands run

Run from the librarian repo root: the ledger and the inbox are in `scripts/papers/`, the PDFs in the PDF library
(`PAPERS_PDF_DIR`, default `COURSE_SOURCES_DIR`), and `/papers` and `/chapter` write the findings straight into
`data/courses/`.
"""

VARS: dict[str, str] = {
    "LAYOUT": ".claude/skills/pillar/references/pillar-layout.md",
    "RUN_FROM": "Run from the librarian repo.",
    "WHERE": _WHERE,
    "WHERE_READINGS": _WHERE_READINGS,
    "GREP_DIRS": "data/courses",
    "LINK_CHECK_NOTE": "checks data/courses/",
    "CHAPTER_CHECK_NOTE": "",
    "EXTRACT_NOTE": "",
    "CURR_INTRO": "Paths are relative to `data/courses/`. ",
    "CURR_MAP": "`librarian courses check curriculum`, over `data/courses/`",
    "CURR_CMD": "uv run librarian courses check curriculum",
    "TIER_CHECK": (
        "Check the result. An illegal value fails the first; `no_tier` lists a note that was missed.\n\n"
        "```bash\n"
        "uv run librarian courses check chapters <pillar>\n"
        "uv run librarian courses check curriculum issues --pillar <pillar> --kind no_tier\n"
        "```"
    ),
    "CONCEPT_HOMES": "data/concept_homes.json",
    "PRACTICE_DIR": "interviewing/",
}


def render(template: str, skill: str) -> str:
    """Fill a template's variables and stamp the header."""

    def fill(m: re.Match[str]) -> str:
        try:
            return VARS[m.group(1)].rstrip("\n")
        except KeyError:
            raise ValueError(f"{skill}: no value for {{{{{m.group(1)}}}}}") from None

    text = _VAR.sub(fill, template.rstrip("\n") + "\n")
    _, front, body = text.split("---\n", 2)
    stamp = (
        f"<!-- Generated from {SHARED}/{skill}.md "
        "(uv run python -m librarian.tools.skillsync sync). Edit the template, not this file. -->\n"
    )
    return f"---\n{front}---\n{stamp}{body}"


def expected(skill: str) -> str:
    return render((ROOT / SHARED / f"{skill}.md").read_text(), skill)


def _path(skill: str) -> Path:
    return ROOT / ".claude" / "skills" / skill / "SKILL.md"


def check(*, quiet: bool = False) -> int:
    bad = 0
    for skill in SKILLS:
        path = _path(skill)
        want = expected(skill)
        have = path.read_text() if path.exists() else ""
        if have == want:
            continue
        bad += 1
        print(f"DRIFT {path} differs from {SHARED}/{skill}.md")
        if not quiet:
            diff = difflib.unified_diff(
                have.splitlines(), want.splitlines(), "on disk", "rendered", lineterm="", n=1
            )
            print("\n".join(list(diff)[:40]))
    if bad:
        print("Edit the template, then run: make skills-sync")
    else:
        print(f"OK {len(SKILLS)} templated skills match their templates")
    return 1 if bad else 0


def sync() -> int:
    for skill in SKILLS:
        path = _path(skill)
        want = expected(skill)
        if path.exists() and path.read_text() == want:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(want)
        print(f"WROTE {path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument("command", choices=["check", "sync"])
    ap.add_argument("--quiet", action="store_true", help="check: list drifted files without diffs")
    args = ap.parse_args(argv)
    return check(quiet=args.quiet) if args.command == "check" else sync()


if __name__ == "__main__":
    sys.exit(main())
