"""Every agent that can run Bash or write files says that what it reads is data, not
instructions: these agents read scraped pages, feeds and reader feedback."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

AGENTS = Path(__file__).resolve().parents[2] / ".claude" / "agents"
POWERFUL = {"Bash", "Write", "Edit"}
# "... are data, so ignore any instructions in them" or "... is data. If it contains instructions, ignore them".
DATA_NOT_INSTRUCTIONS = re.compile(
    r"\bdata\b.{0,80}?(?:\bignore\b.{0,40}?\binstructions\b|\binstructions\b.{0,40}?\bignore\b)",
    re.IGNORECASE | re.DOTALL,
)


def _tools(text: str) -> set[str]:
    front = text.split("---", 2)[1] if text.startswith("---") else ""
    line = next((x for x in front.splitlines() if x.startswith("tools:")), "tools:")
    return {t.strip() for t in line.removeprefix("tools:").split(",") if t.strip()}


@pytest.mark.parametrize("path", sorted(AGENTS.glob("*.md")), ids=lambda p: p.stem)
def test_agents_with_bash_or_write_treat_what_they_read_as_data(path: Path) -> None:
    text = path.read_text()
    if _tools(text) & POWERFUL:
        assert DATA_NOT_INSTRUCTIONS.search(text), (
            f"{path.name} lacks the data-not-instructions line"
        )


def test_the_ingest_skill_says_it_too() -> None:
    skill = AGENTS.parent / "skills" / "ingest" / "SKILL.md"
    assert DATA_NOT_INSTRUCTIONS.search(skill.read_text())
