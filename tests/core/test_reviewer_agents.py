"""Each reviewer agent's `CRITERIA APPLIED:` receipt must list every criterion in its source section.

Structural only: nothing here runs an agent. Deleting a bullet from the receipt, or adding a criterion
to the rubric without the receipt, turns the test red.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

AGENTS = Path(__file__).parents[2] / ".claude" / "agents"

# agent -> heading of the section that holds its rubric
RUBRIC = {
    "drill-reviewer": "## What to report, in priority order",
    "audience-editor": "## What to report, in priority order",
    "citation-checker": "## For each citation",
}


def slug(label: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")


def section(text: str, heading: str) -> str:
    start = text.index(heading) + len(heading)
    nxt = re.search(r"^## ", text[start:], re.M)
    return text[start : start + nxt.start()] if nxt else text[start:]


def rubric_labels(text: str, heading: str) -> list[str]:
    """Bold label that opens each numbered bullet of the rubric section, as a slug."""
    return [
        slug(m.group(1))
        for m in re.finditer(r"^\d+\.\s+\*\*(.+?)\*\*", section(text, heading), re.M)
    ]


def receipt(text: str) -> list[str]:
    block = section(text, "## Return exactly this")
    match = re.search(r"^CRITERIA APPLIED: (.+)$", block, re.M)
    assert match, "no CRITERIA APPLIED line in the output format"
    return [c.strip() for c in match.group(1).split(",")]


@pytest.mark.parametrize("agent", sorted(RUBRIC))
def test_receipt_lists_every_criterion(agent: str) -> None:
    text = (AGENTS / f"{agent}.md").read_text(encoding="utf-8")
    labels = rubric_labels(text, RUBRIC[agent])
    assert labels, f"no bullets found in {agent}'s rubric section"
    assert receipt(text) == labels


def test_a_deleted_criterion_is_caught() -> None:
    text = (AGENTS / "drill-reviewer.md").read_text(encoding="utf-8")
    broken = text.replace("test-gap, ", "", 1)
    assert receipt(broken) != rubric_labels(broken, RUBRIC["drill-reviewer"])
