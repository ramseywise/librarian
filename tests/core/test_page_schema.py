"""The page frontmatter model, and lint reading its verdicts."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from librarian.wiki.lint import Finding, dead_sources, lint, topics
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


# ---------------------------------------------------------------------------
# Added from the 2026-12-27 manual mutation pass (schema.py, lint.py: lint / dead_sources /
# topics / Finding). Absent-case twins sit next to the "present and valid" tests above.
# ---------------------------------------------------------------------------

SUMMARY = "summary: A summary with more than eight words in it for sure.\n"


def _page(title: str, tags: str = "[rag, concept]", extra: str = "", summary: str = SUMMARY) -> str:
    return f"title: {title}\ntags: {tags}\n{summary}updated: 2026-11-01\n{extra}"


def _see(*targets: str) -> str:
    return "# T\n\n## See Also\n" + "".join(f"- [[{t}]]\n" for t in targets)


def _found(wiki: Path, today: date = date(2026, 11, 7)) -> list[tuple[str, str, str]]:
    return [(f.severity, f.page, f.message) for f in lint(wiki, today)]


def test_absent_optional_fields_validate_with_empty_defaults() -> None:
    required_only = {k: GOOD[k] for k in ("title", "tags", "summary", "updated")}
    fm = PageFrontmatter.model_validate(required_only)
    assert fm.sources == [] and fm.aliases == [] and fm.model_extra == {}
    report = frontmatter_problems(required_only)
    assert report.missing == [] and report.malformed == []


def test_every_required_field_absent_is_missing_not_malformed() -> None:
    report = frontmatter_problems({})
    assert report.missing == ["title", "tags", "summary", "updated"]
    assert report.malformed == []
    for key in ("title", "tags", "summary", "updated"):
        meta = {k: v for k, v in GOOD.items() if k != key}
        assert frontmatter_problems(meta).missing == [key]
        assert frontmatter_problems(meta).malformed == []


def test_page_sources_ignores_a_value_that_is_neither_string_nor_list() -> None:
    assert page_sources({"sources": {"a": 1}}) == []
    assert page_sources({"sources": 5}) == []


def test_tag_issues_severity_and_exact_topic_wording() -> None:
    domains = {"rag"}
    (issue,) = tag_issues(["concept"], domains=domains, topics=None)
    assert (issue.severity, issue.message) == ("WARN", "no domain tag")
    # exactly one topic held: fine; none or two: a WARN that names what was found
    assert tag_issues(["rag", "concept", "a"], domains=domains, topics={"a", "b"}) == []
    (issue,) = tag_issues(["rag", "concept", "b", "a"], domains=domains, topics={"a", "b"})
    assert (issue.severity, issue.message) == ("WARN", "topics a, b: needs one from _topics.yaml")
    (issue,) = tag_issues(["rag", "concept"], domains=domains, topics={"a"})
    assert (issue.severity, issue.message) == ("WARN", "no topic: needs one from _topics.yaml")


def test_finding_escapes_invisible_characters_in_page_and_message() -> None:
    finding = Finding("WARN", "rag/a\u202eb.md", "bad\u200bvalue")
    assert finding.page == "rag/a\\u202eb.md" and finding.message == "bad\\u200bvalue"
    assert Finding("NOTE", "rag/a.md", "plain, ünïcode").message == "plain, ünïcode"


def test_topics_reads_the_file_and_is_empty_when_absent(tmp_path: Path) -> None:
    assert topics(tmp_path) == {}
    (tmp_path / "_topics.yaml").write_text("harness: [a, b]\nempty:\n")
    assert topics(tmp_path) == {"harness": {"a", "b"}, "empty": set()}
    (tmp_path / "_topics.yaml").write_text("")
    assert topics(tmp_path) == {}


def test_lint_parse_failure_is_one_blocker(tmp_path: Path) -> None:
    wiki = tmp_path / "wiki"
    _write(wiki, "rag/hub.md", _page("Hub"), _see("Broken"))
    path = wiki / "rag" / "broken.md"
    path.write_text("---\ntitle: [unclosed\n---\n\n" + _see("Hub"))
    assert _found(wiki) == [("BLOCKER", "rag/broken.md", "frontmatter does not parse")]


def test_lint_reads_a_page_with_bytes_that_are_not_utf8(tmp_path: Path) -> None:
    wiki = tmp_path / "wiki"
    _write(wiki, "rag/hub.md", _page("Hub"), _see("Odd"))
    odd = wiki / "rag" / "odd.md"
    odd.write_bytes(
        b"---\n"
        + _page("Odd").encode()
        + b"---\n\n# T\n\nbad byte \xff here\n\n## See Also\n- [[Hub]]\n"
    )
    assert _found(wiki) == []


def test_lint_names_every_missing_and_malformed_field_in_order(tmp_path: Path) -> None:
    wiki = tmp_path / "wiki"
    _write(wiki, "rag/hub.md", _page("Hub"), _see("Gaps", "Odd"))
    _write(wiki, "rag/gaps.md", "tags: [rag, concept]\nupdated: 2026-11-01\n", _see("Hub"))
    _write(
        wiki,
        "rag/odd.md",
        _page("Odd", extra="sources:\n  a: 1\n").replace("updated: 2026-11-01", "updated: someday"),
        _see("Hub"),
    )
    assert _found(wiki) == [
        ("BLOCKER", "rag/gaps.md", "missing frontmatter: title, summary"),
        ("WARN", "rag/odd.md", "malformed frontmatter: sources, updated"),
    ]


def test_lint_findings_are_exact_and_ranked(tmp_path: Path) -> None:
    wiki = tmp_path / "wiki"
    (wiki).mkdir()
    (wiki / "_topics.yaml").write_text("harness: [alpha, beta]\n")
    hub_body = (
        "# Hub\n\n## See Also\n"
        "- [[Hub`x`]]\n"  # a code span is removed, so this is [[Hub]]
        "- `[[Not A Link]]`\n"
        "- [[Private]]\n"  # the bare word is left to `wiki check`
        "- [[Old Name]]\n"  # a tombstone's title still resolves
        "- [[Missing Page]]\n"
        "- [[Conflicted]]\n- [[Short]]\n- [[Exact]]\n- [[Edge]]\n- [[Late]]\n- [[Nosee]]\n"
        "- [[Twin A]]\n- [[twin-b]]\n- [[twin-c]]\n- [[Al A]]\n- [[al-b]]\n- [[Same Rag]]\n- [[Same Llm]]\n- [[Gone A]]\n- [[Gone B]]\n"
        "- [[Topic Free]]\n- [[Topic One]]\n"
    )
    _write(wiki, "rag/hub.md", _page("Hub"), hub_body)
    back = _see("Hub")
    _write(wiki, "rag/conflicted.md", _page("Conflicted", "[rag, concept, conflict]"), back)
    _write(
        wiki, "rag/old.md", _page("Old Name", "[rag, concept, tombstone]"), "[[Hub]] — supersedes\n"
    )
    _write(wiki, "rag/short.md", _page("Short", summary="summary: Too short.\n"), back)
    eight = "summary: one two three four five six seven eight\n"
    _write(wiki, "rag/exact.md", _page("Exact", summary=eight), back)
    # STALE_DAYS is 60: 2026-09-08 is exactly 60 days before the run date, 09-07 is 61.
    _write(wiki, "rag/edge.md", _page("Edge").replace("2026-11-01", "2026-09-08"), back)
    _write(wiki, "rag/late.md", _page("Late").replace("2026-11-01", "2026-09-07"), back)
    _write(wiki, "rag/nosee.md", _page("Nosee"), "# T\n\nNo links back, no section either.\n")
    # three pages with one title, two with one alias, one stem in two directories
    for n in "abc":
        _write(wiki, f"rag/twin-{n}.md", _page("Twin A"), back)
    _write(wiki, "rag/al-a.md", _page("Al A", extra="aliases: [Shared Name]\n"), back)
    _write(wiki, "rag/al-b.md", _page("Al B", extra="aliases: [Shared Name]\n"), back)
    _write(wiki, "rag/same.md", _page("Same Rag"), back)
    _write(wiki, "llm/same.md", _page("Same Llm", "[llm, concept]"), back)
    # two tombstones sharing a title do not collide with the live set
    _write(wiki, "rag/gone-a.md", _page("Gone A", "[rag, concept, tombstone]"), "[[Hub]]\n")
    _write(wiki, "rag/gone-b.md", _page("Gone A", "[rag, concept, tombstone]"), "[[Hub]]\n")
    _write(wiki, "rag/island.md", _page("Island"), back)  # nothing links to it
    # topics: one held is fine, none is a WARN; a directory not in _topics.yaml has no rule
    _write(wiki, "harness/topic-one.md", _page("Topic One", "[harness, concept, alpha]"), back)
    _write(wiki, "harness/topic-free.md", _page("Topic Free", "[harness, concept]"), back)
    assert _found(wiki) == [
        ("BLOCKER", "rag/conflicted.md", "tagged conflict (unresolved)"),
        ("BLOCKER", "rag/hub.md", "dead wikilink: [[Missing Page]]"),
        ("WARN", "harness/topic-free.md", "no topic: needs one from _topics.yaml"),
        (
            "WARN",
            "rag/al-a.md",
            "alias 'shared-name' also claimed by rag/al-b.md: links resolve to this page",
        ),
        ("WARN", "rag/island.md", "orphan (no inbound link)"),
        ("WARN", "rag/late.md", "stale (updated 2026-09-07)"),
        (
            "WARN",
            "rag/twin-a.md",
            "title 'twin-a' also claimed by rag/twin-b.md, rag/twin-c.md: links resolve to this page",
        ),
        ("NOTE", "rag/nosee.md", "no See Also section"),
        ("NOTE", "rag/short.md", "summary too short (2 words)"),
    ]


def _src_page(title: str, *sources: str, tags: str = "[rag, concept]") -> str:
    entries = "".join(f"  - {s!r}\n" for s in sources)
    return _page(title, tags, f"sources:\n{entries}" if sources else "")


def _raw(root: Path, *names: str) -> Path:
    (root / "data" / "raw").mkdir(parents=True, exist_ok=True)
    for name in names:
        (root / "data" / "raw" / name).write_text("x")
    return root / "data" / "wiki"


def _dead(wiki: Path, root: Path) -> list[tuple[str, str, str]]:
    return [(f.severity, f.page, f.message) for f in dead_sources(wiki, root)]


def test_dead_sources_without_a_sources_key_reports_nothing(tmp_path: Path) -> None:
    wiki = _raw(tmp_path, "here.md")
    _write(wiki, "rag/p.md", _page("P"))
    assert _dead(wiki, tmp_path) == []


def test_dead_sources_without_a_raw_tree_reports_nothing(tmp_path: Path) -> None:
    wiki = tmp_path / "data" / "wiki"
    _write(wiki, "rag/p.md", _src_page("P", "data/raw/gone.md"))
    assert _dead(wiki, tmp_path) == []


def test_dead_sources_entry_kinds_each_count_once_toward_live(tmp_path: Path) -> None:
    wiki = _raw(tmp_path, "here.md")
    # blank entry first, then a URL, an on-disk path and a dead one: one WARN, no BLOCKER
    sources = ("  ", "http://example.com/a", "https://example.com/b", "data/raw/here.md")
    _write(wiki, "rag/p.md", _src_page("P", *sources, "data/raw/gone.md"))
    assert _dead(wiki, tmp_path) == [("WARN", "rag/p.md", "source not on disk: data/raw/gone.md")]


def test_dead_sources_one_url_and_one_path_on_disk_leave_a_page_supported(tmp_path: Path) -> None:
    # each counts +1 toward live, so a dead third entry is a WARN and never a BLOCKER
    wiki = _raw(tmp_path, "here.md")
    sources = ("https://example.com/a", "data/raw/here.md", "data/raw/gone.md")
    _write(wiki, "rag/p.md", _src_page("P", *sources))
    assert _dead(wiki, tmp_path) == [("WARN", "rag/p.md", "source not on disk: data/raw/gone.md")]


def test_dead_sources_url_then_dead_path_still_reports_the_path(tmp_path: Path) -> None:
    wiki = _raw(tmp_path, "here.md")
    _write(wiki, "rag/p.md", _src_page("P", "https://example.com/a", "data/raw/gone.md"))
    _write(wiki, "rag/q.md", _src_page("Q", "data/raw/here.md"))
    assert _dead(wiki, tmp_path) == [("WARN", "rag/p.md", "source not on disk: data/raw/gone.md")]


def test_a_page_with_nothing_left_on_disk_is_a_blocker(tmp_path: Path) -> None:
    wiki = _raw(tmp_path, "here.md")
    _write(wiki, "rag/a.md", _src_page("A", "data/raw/here.md", "data/raw/here.md"))
    _write(wiki, "rag/b.md", _src_page("B", "data/raw/gone-b.md"))
    _write(wiki, "rag/c.md", _src_page("C", "data/raw/gone-c.md", "data/raw/here.md"))
    assert _dead(wiki, tmp_path) == [
        ("WARN", "rag/b.md", "source not on disk: data/raw/gone-b.md"),
        ("BLOCKER", "rag/b.md", "unsupported: no `sources:` entry is left on disk"),
        ("WARN", "rag/c.md", "source not on disk: data/raw/gone-c.md"),
    ]


def test_dead_sources_keeps_every_pages_findings_in_page_order(tmp_path: Path) -> None:
    wiki = _raw(tmp_path, "a.md", "b.md", "c.md")
    for n, raw in zip("xyz", "abc", strict=True):
        _write(wiki, f"rag/{n}.md", _src_page(n, f"data/raw/{raw}.md", f"data/raw/gone-{n}.md"))
    assert _dead(wiki, tmp_path) == [
        ("WARN", f"rag/{n}.md", f"source not on disk: data/raw/gone-{n}.md") for n in "xyz"
    ]


def test_dead_sources_skips_tombstones_and_unparsed_pages_without_stopping(tmp_path: Path) -> None:
    wiki = _raw(tmp_path, "here.md")
    # "a-" sorts first: a tombstone, then a broken page, then a live page that must still be read
    tomb = _src_page("Tomb", "data/raw/gone.md", tags="[rag, concept, tombstone]")
    _write(wiki, "rag/a-tomb.md", tomb)
    (wiki / "rag" / "b-broken.md").write_text("---\ntitle: [unclosed\n---\n\nbody\n")
    live = _src_page("Live", "data/raw/here.md", "data/raw/gone-live.md")
    _write(wiki, "rag/c-live.md", live)
    assert _dead(wiki, tmp_path) == [
        ("WARN", "rag/c-live.md", "source not on disk: data/raw/gone-live.md")
    ]


def test_dead_sources_reads_a_page_with_bytes_that_are_not_utf8(tmp_path: Path) -> None:
    wiki = _raw(tmp_path, "here.md")
    (wiki / "rag").mkdir(parents=True)
    body = _src_page("Odd", "data/raw/here.md", "data/raw/gone.md")
    (wiki / "rag" / "odd.md").write_bytes(b"---\n" + body.encode() + b"---\n\nbad \xff byte\n")
    assert _dead(wiki, tmp_path) == [("WARN", "rag/odd.md", "source not on disk: data/raw/gone.md")]


def _skipped(on_disk: int, named: int) -> str:
    return (
        f"dead-source check skipped: {on_disk} of the {named} local `sources:` paths are "
        "on disk, so this is not the raw tree the wiki was compiled from"
    )


def test_dead_sources_is_one_note_when_fewer_than_half_the_paths_exist(tmp_path: Path) -> None:
    wiki = _raw(tmp_path, "one.md")
    _write(wiki, "rag/p.md", _src_page("P", "data/raw/one.md", "data/raw/g1.md", "data/raw/g2.md"))
    assert _dead(wiki, tmp_path) == [("NOTE", "raw tree", _skipped(1, 3))]


def test_dead_sources_none_on_disk_is_the_same_note(tmp_path: Path) -> None:
    wiki = _raw(tmp_path)
    _write(wiki, "rag/p.md", _src_page("P", "data/raw/g1.md", "data/raw/g2.md"))
    assert _dead(wiki, tmp_path) == [("NOTE", "raw tree", _skipped(0, 2))]


def test_dead_sources_exactly_half_on_disk_is_judged(tmp_path: Path) -> None:
    wiki = _raw(tmp_path, "one.md")
    _write(wiki, "rag/p.md", _src_page("P", "data/raw/one.md", "data/raw/g1.md"))
    assert _dead(wiki, tmp_path) == [("WARN", "rag/p.md", "source not on disk: data/raw/g1.md")]
