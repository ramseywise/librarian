"""Every path a SANYI.md `paths:` line names must exist (#257 item 3).

A contract entry whose path matches nothing guards nothing. A path may be a file,
a directory, a glob (must match at least one path) or a `{a,b}` brace group. A path
that git ignores (`.env`, `data/wiki/private/`) may be absent on a clean checkout.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SANYI = REPO / "docs" / "SANYI.md"


def _split_top_level(text: str) -> list[str]:
    """Split on commas that are not inside a {...} group."""
    parts, depth, cur = [], 0, ""
    for ch in text:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    return [p.strip() for p in parts if p.strip()]


def _expand_braces(pattern: str) -> list[str]:
    m = re.search(r"\{([^{}]*)\}", pattern)
    if not m:
        return [pattern]
    out: list[str] = []
    for alt in m.group(1).split(","):
        out.extend(_expand_braces(pattern[: m.start()] + alt + pattern[m.end() :]))
    return out


def contract_paths(text: str) -> list[tuple[int, str]]:
    """(line number, path) for every entry on a `- paths:` line and its continuations."""
    found: list[tuple[int, str]] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if lines[i].startswith("- paths:"):
            start = i + 1
            body = lines[i][len("- paths:") :]
            while i + 1 < len(lines) and lines[i + 1].startswith("  ") and lines[i + 1].strip():
                i += 1
                body += " " + lines[i].strip()
            for entry in _split_top_level(body):
                for path in _expand_braces(entry):
                    found.append((start, path))
        i += 1
    return found


def _is_ignored(path: str) -> bool:
    # Keep a trailing slash: on a clean checkout `data/wiki/private/` is absent, and git
    # matches a directory-only pattern against a missing path only when the slash says so.
    r = subprocess.run(["git", "check-ignore", "-q", path], cwd=REPO, capture_output=True)
    return r.returncode == 0


def _missing(text: str) -> list[str]:
    bad = []
    for line, path in contract_paths(text):
        ok = any(REPO.glob(path)) if any(c in path for c in "*?[") else (REPO / path).exists()
        if not ok and not _is_ignored(path):
            bad.append(f"docs/SANYI.md:{line}: {path}")
    return bad


def test_every_contract_path_exists() -> None:
    assert _missing(SANYI.read_text()) == []


def test_checker_flags_a_dead_path_and_an_unmatched_glob() -> None:
    text = (
        "- paths: src/librarian/api/, app/backend/,\n"
        "  src/librarian/{agent,nope}/tools.py, src/librarian/*/zzz_nothing.py\n"
        "- contract: x\n"
    )
    assert _missing(text) == [
        "docs/SANYI.md:1: app/backend/",
        "docs/SANYI.md:1: src/librarian/nope/tools.py",
        "docs/SANYI.md:1: src/librarian/*/zzz_nothing.py",
    ]
