"""The page frontmatter model, and lint reading its verdicts."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from librarian.wiki.lint import dead_sources, lint
from librarian.wiki.schema import (
    PageFrontmatter,
    frontmatter_problems,
    page_sources,
    tag_issues,
)

GOOD = {
    "title": "A Page",
    "tags": ["rag", "concept"],
    "summary": "One sentence about what this page is and why it matters.",
    "updated": date(2026, 11, 1),
    "sources": ["data/raw/x.md"],
}


def test_good_frontmatter_validates_and_keeps_extra_keys() -> None:
    fm = PageFrontmatter.model_validate({**GOOD, "aliases": "Old Name", "confidence": "high"})
    assert fm.aliases == ["Old Name"] and fm.updated == date(2026, 11, 1)
    assert fm.model_extra == {"confidence": "high"}
    assert not frontmatter_problems(GOOD).missing and not frontmatter_problems(GOOD).malformed


def test_lenient_where_the_readers_are() -> None:
    meta = {**GOOD, "tags": "rag", "updated": "2026-11-01", "sources": None}
    assert frontmatter_problems(meta).missing == [] and frontmatter_problems(meta).malformed == []
    assert PageFrontmatter.model_validate(meta).tags == ["rag"]


def test_missing_uses_the_old_falsy_rule_in_field_order() -> None:
    report = frontmatter_problems({"title": "", "tags": [], "updated": date(2026, 1, 1)})
    assert report.missing == ["title", "tags", "summary"]
    assert report.malformed == []


def test_malformed_is_present_but_the_wrong_shape() -> None:
    report = frontmatter_problems({**GOOD, "updated": "last week", "sources": {"a": 1}})
    assert report.missing == [] and report.malformed == ["sources", "updated"]


def test_page_sources_is_forgiving() -> None:
    assert page_sources({}) == [] and page_sources({"sources": "a.md"}) == ["a.md"]
    assert page_sources({"sources": ["a", 2]}) == ["a", "2"]


def test_tag_issues() -> None:
    domains = {"rag"}
    assert tag_issues(["rag", "concept"], domains=domains, topics=None) == []
    assert [i.message for i in tag_issues(["concept"], domains=domains, topics=None)] == [
        "no domain tag"
    ]
    (issue,) = tag_issues(["rag"], domains=domains, topics=None)
    assert issue.message.startswith("no type tag: needs exactly one of concept, pattern")
    (issue,) = tag_issues(["rag", "concept", "pattern"], domains=domains, topics=None)
    assert issue.message.startswith("types concept, pattern:")
    # `conflict` is an overlay, not a second type.
    assert tag_issues(["rag", "concept", "conflict"], domains=domains, topics=None) == []
    (issue,) = tag_issues(["rag", "concept"], domains=domains, topics={"a", "b"})
    assert issue.message == "no topic: needs one from _topics.yaml"


def _write(wiki: Path, rel: str, fm: str, body: str = "# T\n\n## See Also\n- [[Hub]]\n") -> None:
    path = wiki / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\n{fm}---\n\n{body}")


def test_lint_reports_malformed_and_type_tags_but_keeps_missing_message(tmp_path: Path) -> None:
    wiki = tmp_path / "wiki"
    summary = "summary: A summary with more than eight words in it for sure.\n"
    _write(wiki, "rag/hub.md", f"title: Hub\ntags: [rag, concept]\n{summary}updated: 2026-11-01\n")
    _write(wiki, "rag/bad.md", f"title: Bad\ntags: [rag, concept]\n{summary}updated: someday\n")
    _write(wiki, "rag/untyped.md", f"title: Untyped\ntags: [rag]\n{summary}updated: 2026-11-01\n")
    _write(wiki, "rag/nosummary.md", "title: NoSum\ntags: [rag, concept]\nupdated: 2026-11-01\n")
    found = {(f.severity, f.page, f.message.split(":")[0]) for f in lint(wiki, date(2026, 11, 7))}
    assert ("WARN", "rag/bad.md", "malformed frontmatter") in found
    assert ("WARN", "rag/untyped.md", "no type tag") in found
    assert ("BLOCKER", "rag/nosummary.md", "missing frontmatter") in found
    assert not [f for f in found if f[1] == "rag/hub.md" and f[0] != "NOTE"]


def test_dead_sources_checks_local_paths_only(tmp_path: Path) -> None:
    root = tmp_path
    wiki = root / "data" / "wiki"
    (root / "data" / "raw").mkdir(parents=True)
    (root / "data" / "raw" / "here.md").write_text("x")
    (root / "data" / "raw" / "dir").mkdir()
    fm = (
        "title: P\ntags: [rag, concept]\nsummary: A summary with more than eight words in it.\n"
        "updated: 2026-11-01\nsources:\n  - data/raw/here.md\n  - data/raw/gone.md\n"
        "  - data/raw/dir/\n  - https://example.com/x\n"
    )
    _write(wiki, "rag/p.md", fm)
    _write(wiki, "private/q.md", fm)
    findings = dead_sources(wiki, root)
    assert [(f.severity, f.page, f.message) for f in findings] == [
        ("WARN", "rag/p.md", "source not on disk: data/raw/gone.md")
    ]


@pytest.mark.parametrize("value", [None, [], ""])
def test_empty_sources_is_not_a_dead_source(tmp_path: Path, value: object) -> None:
    wiki = tmp_path / "data" / "wiki"
    _write(
        wiki,
        "rag/p.md",
        "title: P\ntags: [rag, concept]\nsummary: A summary with more than eight words in it.\n"
        f"updated: 2026-11-01\nsources: {value if value is not None else ''}\n",
    )
    assert dead_sources(wiki, tmp_path) == []
