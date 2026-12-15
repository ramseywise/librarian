"""The reading-pipeline skills are rendered from `.claude/skills/_shared/` templates.

Each `SKILL.md` must match its render, and no render may still point at the retired
learn-ai-engineering checkout.
"""

from __future__ import annotations

import re

import pytest

from librarian.tools import skillsync

ROOT = skillsync.ROOT


@pytest.mark.parametrize("skill", skillsync.SKILLS)
def test_own_copy_matches_template(skill: str) -> None:
    on_disk = (ROOT / ".claude" / "skills" / skill / "SKILL.md").read_text()
    assert on_disk == skillsync.expected(skill), (
        f"{skill} drifted from {skillsync.SHARED}/{skill}.md: edit the template, run `make skills-sync`"
    )


@pytest.mark.parametrize("skill", skillsync.SKILLS)
def test_render_is_complete(skill: str) -> None:
    text = skillsync.expected(skill)
    assert not re.search(r"\{\{[#/A-Za-z_]*\}?\}", text)
    assert "Generated from" in text


@pytest.mark.parametrize("skill", skillsync.SKILLS)
def test_render_has_no_sibling_repo(skill: str) -> None:
    text = skillsync.expected(skill)
    assert "learn-ai-engineering" not in text
    assert "courses import" not in text


def test_unknown_variable_fails() -> None:
    with pytest.raises(ValueError, match="no value"):
        skillsync.render("---\nname: x\n---\n{{NOPE}}\n", "x")


def test_check_passes() -> None:
    assert skillsync.check(quiet=True) == 0
