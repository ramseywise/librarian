"""Model ids in course code blocks must be priced and current (issue #243, item 1).

An id in a fenced code block of a public course note must be a key of
`librarian.pricing.PRICES` and belong to the current generation or newer (major
version >= that of `DEFAULT_CHAT_MODEL`). An older id needs an `OLD_ON_PURPOSE`
entry with a reason; an entry whose id left the note's code blocks fails.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from librarian.pricing import DEFAULT_CHAT_MODEL, PRICES

REPO = Path(__file__).resolve().parents[2]
COURSES = REPO / "data" / "courses"

_ID = re.compile(r"(?:anthropic:)?(claude-[a-z]+-[0-9]+(?:-[0-9]+)*)")
_DATE = re.compile(r"-\d{8}$")
_FENCE = re.compile(r"^([ \t]*)(`{3,}|~{3,})[^\n]*\n(.*?)^\1\2[`~]*[ \t]*$", re.S | re.M)

# (note path relative to the repo, model id) -> why the older id stays.
OLD_ON_PURPOSE: dict[tuple[str, str], str] = {}


def _major(model_id: str) -> int:
    """The major version of `claude-<family>-<major>[-<minor>]`."""
    return int(re.match(r"claude-[a-z]+-(\d+)", model_id).group(1))  # type: ignore[union-attr]


CURRENT_MAJOR = _major(DEFAULT_CHAT_MODEL)


def code_block_ids(text: str) -> set[str]:
    """Model ids (prefix and date suffix stripped) found inside fenced code blocks."""
    found: set[str] = set()
    for match in _FENCE.finditer(text):
        for raw in _ID.findall(match.group(3)):
            found.add(_DATE.sub("", raw))
    return found


def problems(rel: str, ids: set[str]) -> list[str]:
    """Why each id in `ids` (from note `rel`) is not acceptable, empty when all are."""
    out = []
    for model_id in sorted(ids):
        if (rel, model_id) in OLD_ON_PURPOSE:
            continue
        if model_id not in PRICES:
            out.append(f"{rel}: {model_id} is not a key of librarian.pricing.PRICES")
        elif _major(model_id) < CURRENT_MAJOR:
            out.append(f"{rel}: {model_id} is older than {DEFAULT_CHAT_MODEL}'s generation")
    return out


def _public_notes() -> list[Path]:
    return sorted(p for p in COURSES.rglob("*.md") if "private" not in p.relative_to(COURSES).parts)


def _rel(path: Path) -> str:
    return path.relative_to(REPO).as_posix()


def test_code_block_model_ids_are_current() -> None:
    bad: list[str] = []
    for path in _public_notes():
        bad += problems(_rel(path), code_block_ids(path.read_text(encoding="utf-8")))
    assert not bad, "\n".join(bad)


def test_old_on_purpose_entries_still_appear() -> None:
    stale = []
    for (rel, model_id), reason in OLD_ON_PURPOSE.items():
        assert reason.strip(), f"{rel}: {model_id} needs a reason"
        path = REPO / rel
        if not path.exists() or model_id not in code_block_ids(path.read_text(encoding="utf-8")):
            stale.append(f"{rel}: {model_id} no longer appears in a code block; drop the entry")
    assert not stale, "\n".join(stale)


@pytest.mark.parametrize(
    ("block", "expect_bad"),
    [
        ("```python\nm = 'claude-sonnet-9-9'\n```", True),  # unpriced
        ("```python\nm = 'anthropic:claude-sonnet-9-9-20260101'\n```", True),
        ("```python\nm = 'claude-sonnet-4-6'\n```", True),  # priced but old
        ("```python\nm = 'claude-sonnet-5-5-20260101'\n```", False),
        ("prose mentions claude-sonnet-9-9 outside a block", False),
    ],
)
def test_checker_catches_bad_ids(block: str, expect_bad: bool) -> None:
    assert bool(problems("fixture.md", code_block_ids(block))) is expect_bad
