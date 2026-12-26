"""A visitor's checkout must hold nothing that only works on the owner's machine.

Each check runs over `git ls-files`, skips every path under a `private/` directory without
opening it, and skips entirely outside a git checkout.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]

HOME_PATH = re.compile(r"/Users/[A-Za-z0-9._-]+|/home/[a-z][a-z0-9_-]*")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}")

# Test fixtures that need a made-up home path, and the pre-commit hook that names the pattern.
HOME_PATH_ALLOW = (
    "tests/",
    ".pre-commit-config.yaml",
    "src/librarian/courses/checks/check_chapters.py",
    "src/librarian/ingest/scrape_sessions.py",  # docstring example slug
)
# Paper metadata: author emails on a paper's first page, copied into triage blurbs; ledger rows.
EMAIL_ALLOW = (
    "scripts/papers/blurbs/",
    "scripts/papers/extractions/",
    "scripts/papers/ledger.jsonl",
    "scripts/audit_injection.py",  # git fixture identity on the reserved .invalid TLD
)
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".pptx", ".ico", ".woff", ".woff2"}


def _tracked() -> list[str]:
    if shutil.which("git") is None or not (REPO_ROOT / ".git").exists():
        pytest.skip("not a git checkout")
    out = subprocess.run(
        ["git", "ls-files", "-z"], cwd=REPO_ROOT, capture_output=True, check=True
    ).stdout.decode()
    return [
        p
        for p in out.split("\0")
        if p and "private" not in Path(p).parts and Path(p).suffix.lower() not in BINARY_SUFFIXES
    ]


def _hits(pattern: re.Pattern[str], paths: list[str], allow: tuple[str, ...]) -> list[str]:
    found = []
    for rel in paths:
        if rel.startswith("data/") or rel.startswith(allow):
            continue
        path = REPO_ROOT / rel
        if not path.is_file():  # tracked but deleted in the working tree
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if pattern.search(line):
                found.append(f"{rel}:{n}")
    return found


def test_launch_agent_templates_hold_no_home_path() -> None:
    plists = [p for p in _tracked() if p.endswith(".plist")]
    assert plists, "expected the launch agent templates to be tracked"
    assert _hits(HOME_PATH, plists, ()) == []
    for rel in plists:
        assert "__REPO__" in (REPO_ROOT / rel).read_text(encoding="utf-8"), rel


def test_no_owner_home_paths_in_tracked_files() -> None:
    assert _hits(HOME_PATH, _tracked(), HOME_PATH_ALLOW) == []


def test_no_email_shaped_strings_in_scripts_outside_paper_metadata() -> None:
    paths = [p for p in _tracked() if p.startswith("scripts/")]
    assert _hits(EMAIL, paths, EMAIL_ALLOW) == []


def test_handover_file_is_not_tracked() -> None:
    assert not [p for p in _tracked() if p.startswith(".claude/notes/")]
    assert not [p for p in _tracked() if p == ".claude/settings.local.json"]
