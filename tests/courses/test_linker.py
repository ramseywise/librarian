"""Title mentions in a lesson: which titles the matcher finds (src/librarian/courses/linker.py)."""

from __future__ import annotations

from types import SimpleNamespace

from librarian.courses.linker import _concept_matcher

TITLES = [
    "Query Rewriting",
    "Query Rewriting Loops",
    "Query Routing",
    "C++ Memory Model",
    "BM25",  # one word: never matched
]


def _found(text: str) -> list[str]:
    wiki = {t: SimpleNamespace(id=t, title=t) for t in TITLES}
    matcher, by_title = _concept_matcher(wiki)  # type: ignore[arg-type]
    assert matcher is not None
    return [by_title[m.group(1)] for m in matcher.finditer(text.lower())]


def test_the_longest_title_wins() -> None:
    assert _found("Query rewriting loops, then query rewriting.") == [
        "Query Rewriting Loops",
        "Query Rewriting",
    ]


def test_falls_back_to_a_shorter_title_when_the_longer_one_is_cut_off() -> None:
    assert _found("query rewriting loopsided") == ["Query Rewriting"]


def test_matches_whole_words_only() -> None:
    assert _found("subquery routing, query routings, pre-query routing, query routing-table") == []


def test_regex_characters_in_a_title_are_literal() -> None:
    assert _found("The C++ memory model and BM25") == ["C++ Memory Model"]
