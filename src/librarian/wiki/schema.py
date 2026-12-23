"""The page frontmatter contract as one definition (CLAUDE.md, Page Format and Frontmatter Rules).

`PageFrontmatter` is the shape of a page's YAML: `title`, `tags`, `summary` and `updated` are
required and non-empty, `sources` and `aliases` are optional lists, anything else is kept. Values
are coerced the way the readers already coerce them (a bare string is one tag, `updated` may be a
date, a datetime or an ISO string), so the model is no stricter than the prose contract.

`frontmatter_problems` turns a parsed mapping into what lint reports; `tag_issues` holds the rules
that need the page's directory (domain tag, exactly one type tag, exactly one topic). Tombstones
are exempt from every rule here: callers skip them, as lint does.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

# The six type tags a page carries exactly one of. `conflict` is the seventh in the CLAUDE.md
# table but is an overlay set on top of the page's real type while a contradiction is open.
TYPE_TAGS = ("concept", "pattern", "decision", "project", "comparison", "reference")
REQUIRED_FIELDS = ("title", "tags", "summary", "updated")


def _as_list(value: object) -> object:
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [str(v) for v in value]  # pyright: ignore[reportUnknownVariableType]
    return value


class PageFrontmatter(BaseModel):
    """One wiki page's frontmatter. `extra="allow"`: other keys are the page's own business."""

    model_config = ConfigDict(extra="allow")

    title: str = Field(min_length=1)
    tags: list[str] = Field(min_length=1)
    summary: str = Field(min_length=1)
    updated: date
    sources: list[str] = Field(default_factory=list)
    aliases: list[str] = Field(default_factory=list)

    @field_validator("title", "summary", mode="before")
    @classmethod
    def _text(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("tags", "sources", "aliases", mode="before")
    @classmethod
    def _listish(cls, value: object) -> object:
        return _as_list(value)

    @field_validator("updated", mode="before")
    @classmethod
    def _date(cls, value: object) -> object:
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, str):
            try:
                return date.fromisoformat(value.strip()[:10])
            except ValueError:
                return value
        return value


def page_sources(meta: Mapping[str, Any]) -> list[str]:
    """`sources:` as a list of strings: absent is `[]`, a bare string is one entry."""
    value = _as_list(meta.get("sources"))
    return [str(v) for v in value] if isinstance(value, list) else []  # pyright: ignore[reportUnknownVariableType]


@dataclass
class FrontmatterReport:
    missing: list[str] = field(default_factory=list)  # required and absent or empty
    malformed: list[str] = field(default_factory=list)  # present but the wrong shape


def frontmatter_problems(meta: Mapping[str, Any]) -> FrontmatterReport:
    """What is wrong with a page's frontmatter mapping; empty report when it satisfies the model."""
    bad: set[str] = set()
    try:
        PageFrontmatter.model_validate(dict(meta))
    except ValidationError as exc:
        bad = {str(e["loc"][0]) for e in exc.errors() if e["loc"]}
    # Missing is judged on the raw value, as lint always did.
    missing = [k for k in REQUIRED_FIELDS if not meta.get(k)]
    return FrontmatterReport(missing=missing, malformed=sorted(bad - set(missing)))


@dataclass(frozen=True)
class TagIssue:
    severity: str  # WARN
    message: str


def tag_issues(
    tags: list[str],
    *,
    domains: set[str],
    topics: set[str] | None,
) -> list[TagIssue]:
    """Tag rules for a live page: a domain tag, one type tag, one topic if its directory has any.

    `domains` is every valid domain tag; `topics` is the directory's topic set from
    `_topics.yaml`, or None when the directory lists none.
    """
    out: list[TagIssue] = []
    if not domains & set(tags):
        out.append(TagIssue("WARN", "no domain tag"))
    types = [t for t in tags if t in TYPE_TAGS]
    if len(set(types)) != 1:
        found = f"types {', '.join(sorted(set(types)))}" if types else "no type tag"
        out.append(TagIssue("WARN", f"{found}: needs exactly one of {', '.join(TYPE_TAGS)}"))
    if topics is not None:
        held = sorted(topics & set(tags))
        if len(held) != 1:
            found = f"topics {', '.join(held)}" if held else "no topic"
            out.append(TagIssue("WARN", f"{found}: needs one from _topics.yaml"))
    return out
