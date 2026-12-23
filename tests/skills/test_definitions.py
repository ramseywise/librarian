"""Every skill and agent definition under .claude/ is well-formed and dispatches only what exists.

Skills: `.claude/skills/<dir>/SKILL.md` with YAML frontmatter, `name` equal to `<dir>`, a
non-empty `description`. Agents: `.claude/agents/<name>.md` with `name` (the file stem),
`description` and `model:` (the global rule: repo agent files set a model tier). A SKILL.md
that says it dispatches an agent (`` `x` agent ``, `subagent_type: x`, `dispatch `x` ``) or
invokes a skill (`` `/x` ``) must name one that exists.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

CLAUDE = Path(__file__).parents[2] / ".claude"
SKILL_DIRS = sorted(d for d in (CLAUDE / "skills").iterdir() if d.is_dir() and d.name[0] != "_")
AGENT_FILES = sorted((CLAUDE / "agents").glob("*.md"))

# Agent files that predate the `model:` rule. Which tier each needs is a judgement call, so they
# are reported rather than guessed. The test fails if this set is out of date in either
# direction: a new omission, or one fixed and still listed.
KNOWN_MISSING_MODEL = {"audience-editor", "curriculum-steward", "drill-reviewer"}

_AGENT_REFS = (
    re.compile(r"`([a-z][a-z0-9-]+)`\s+(?:sub)?agents?\b"),
    re.compile(r"subagent_type\W{1,4}([a-z][a-z0-9-]+)"),
    re.compile(r"[Dd]ispatch(?:es|ing)?\s+(?:one\s+|an?\s+|the\s+)?`([a-z][a-z0-9-]+)`"),
)
_SLASH_REF = re.compile(r"`/([a-z][a-z0-9-]+)(?:\s[^`]*)?`")
# Backticked `/word` that are URL or API path fragments, not skill invocations.
_NOT_SKILLS = {"command", "ws"}


def _frontmatter(path: Path) -> dict[str, object]:
    parts = path.read_text().split("---\n", 2)
    assert len(parts) == 3 and parts[0] == "", f"{path}: no frontmatter block"
    meta = yaml.safe_load(parts[1])
    assert isinstance(meta, dict), f"{path}: frontmatter is not a mapping"
    return meta  # pyright: ignore[reportUnknownVariableType]


def _skill_names() -> set[str]:
    return {d.name for d in SKILL_DIRS}


def _agent_names() -> set[str]:
    return {f.stem for f in AGENT_FILES}


@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=lambda d: d.name)
def test_skill_has_name_matching_directory_and_description(skill_dir: Path) -> None:
    skill = skill_dir / "SKILL.md"
    assert skill.is_file(), f"{skill_dir.name} has no SKILL.md"
    meta = _frontmatter(skill)
    assert meta.get("name") == skill_dir.name
    description = meta.get("description")
    assert isinstance(description, str) and description.strip()


@pytest.mark.parametrize("agent_file", AGENT_FILES, ids=lambda f: f.stem)
def test_agent_has_name_description_and_body(agent_file: Path) -> None:
    meta = _frontmatter(agent_file)
    assert meta.get("name") == agent_file.stem
    description = meta.get("description")
    assert isinstance(description, str) and description.strip()


def test_agents_set_a_model() -> None:
    missing = {
        f.stem
        for f in AGENT_FILES
        if not (isinstance(m := _frontmatter(f).get("model"), str) and m.strip())
    }
    assert missing == KNOWN_MISSING_MODEL, (
        f"agents without model: {sorted(missing)}; known and reported: {sorted(KNOWN_MISSING_MODEL)}"
    )


@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=lambda d: d.name)
def test_skill_dispatches_only_agents_and_skills_that_exist(skill_dir: Path) -> None:
    text = (skill_dir / "SKILL.md").read_text()
    agents, skills = _agent_names(), _skill_names()
    named_agents = {m.group(1) for pat in _AGENT_REFS for m in pat.finditer(text)}
    unknown_agents = sorted(named_agents - agents)
    named_skills = {m.group(1) for m in _SLASH_REF.finditer(text)} - _NOT_SKILLS
    unknown_skills = sorted(named_skills - skills)
    assert not unknown_agents, f"{skill_dir.name} dispatches unknown agent(s): {unknown_agents}"
    assert not unknown_skills, f"{skill_dir.name} invokes unknown skill(s): {unknown_skills}"


def test_dispatch_patterns_find_the_known_references() -> None:
    """The scan is not vacuous: the ingest skill names its reviewer, papers its checker."""
    ingest = (CLAUDE / "skills" / "ingest" / "SKILL.md").read_text()
    papers = (CLAUDE / "skills" / "papers" / "SKILL.md").read_text()
    found = {m.group(1) for pat in _AGENT_REFS for m in pat.finditer(ingest + papers)}
    assert {"ingest-reviewer", "citation-checker", "source-reader"} <= found
