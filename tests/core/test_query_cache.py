"""The query cache: what counts as the same query, what scopes an entry, what is never stored.

The embedding model is never loaded here: `_vector` is replaced with fixed unit vectors.
"""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from librarian.retrieval import corpus, index, query_cache, ranking
from librarian.retrieval.query_cache import QueryCache

pytestmark = pytest.mark.unit

SCOPE = ("build-1", "", 10, False, "", True)
ROWS = [("rag/chunking.md", "Chunking", "rag", "s", "body", 0, 0.9)]


def unit(*xs: float) -> np.ndarray:
    v = np.array(xs, dtype=np.float32)
    return v / np.linalg.norm(v)


@pytest.fixture
def vectors(monkeypatch: pytest.MonkeyPatch) -> dict[str, np.ndarray]:
    """Queries mapped to vectors; a query not listed has no vector (embeddings off)."""
    table: dict[str, np.ndarray] = {}
    monkeypatch.setattr(query_cache, "_vector", lambda q: table.get(query_cache.normalise(q)))
    return table


def test_normalise_ignores_case_spacing_and_end_punctuation() -> None:
    assert query_cache.normalise("  What is   RAG? ") == "what is rag"


@pytest.mark.parametrize(
    ("a", "b", "same"),
    [
        ("explain hybrid search", "how does hybrid search work", True),
        ("langgraph checkpointer", "LangGraph checkpointers", True),
        ("short-term memory in agents", "long-term memory in agents", False),
        ("advantages of fine-tuning", "disadvantages of fine-tuning", False),
        ("state management in langgraph", "state management in adk", False),
    ],
)
def test_content_words_separate_a_rewording_from_a_different_question(
    a: str, b: str, same: bool
) -> None:
    assert (query_cache.content_words(a) == query_cache.content_words(b)) is same


def test_exact_hit_needs_no_vector(vectors: dict) -> None:
    cache = QueryCache()
    cache.put(SCOPE, "What is chunking?", ROWS)
    hit = cache.get(SCOPE, "what is  chunking")
    assert hit is not None
    assert (hit.kind, hit.rows) == (query_cache.EXACT, ROWS)


def test_a_rewording_hits_by_meaning(vectors: dict) -> None:
    vectors["explain hybrid search"] = unit(1, 0.1)
    vectors["how does hybrid search work"] = unit(1, 0.2)
    cache = QueryCache()
    cache.put(SCOPE, "explain hybrid search", ROWS)
    hit = cache.get(SCOPE, "How does hybrid search work?")
    assert hit is not None
    assert hit.kind == query_cache.SEMANTIC
    assert 0.9 <= hit.similarity < 1.0


def test_close_vectors_with_a_different_content_word_miss(vectors: dict) -> None:
    # The measured failure of cosine alone: an opposite scores as high as a rewording.
    vectors["short-term memory in agents"] = unit(1, 0.1)
    vectors["long-term memory in agents"] = unit(1, 0.1)
    cache = QueryCache()
    cache.put(SCOPE, "short-term memory in agents", ROWS)
    assert cache.get(SCOPE, "long-term memory in agents") is None


def test_same_words_below_the_threshold_miss(vectors: dict) -> None:
    vectors["dog bites man"] = unit(1, 0)
    vectors["man bites dog"] = unit(0.5, 1)
    cache = QueryCache()
    cache.put(SCOPE, "dog bites man", ROWS)
    assert cache.get(SCOPE, "man bites dog") is None


@pytest.mark.parametrize(
    "other",
    [
        ("build-2", "", 10, False, "", True),
        ("build-1", "rag", 10, False, "", True),
        ("build-1", "", 5, False, "", True),
        ("build-1", "", 10, True, "", True),
        ("build-1", "", 10, False, "cross-encoder", True),
        ("build-1", "", 10, False, "", False),
    ],
)
def test_an_entry_is_only_hit_in_its_own_scope(vectors: dict, other: tuple) -> None:
    cache = QueryCache()
    cache.put(SCOPE, "chunking", ROWS)
    assert cache.get(other, "chunking") is None


def test_a_new_build_drops_the_old_builds_entries(vectors: dict) -> None:
    cache = QueryCache()
    cache.put(SCOPE, "chunking", ROWS)
    cache.put(("build-2", *SCOPE[1:]), "reranking", ROWS)
    assert len(cache) == 1
    assert cache.get(SCOPE, "chunking") is None


def test_the_least_recently_used_entry_is_evicted(
    vectors: dict, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        query_cache,
        "get_settings",
        lambda: SimpleNamespace(query_cache_size=2, query_cache_similarity=0.9),
    )
    cache = QueryCache()
    cache.put(SCOPE, "one", ROWS)
    cache.put(SCOPE, "two", ROWS)
    assert cache.get(SCOPE, "one") is not None  # now the most recent
    cache.put(SCOPE, "three", ROWS)
    assert cache.get(SCOPE, "two") is None
    assert cache.get(SCOPE, "one") is not None


def test_a_hit_returns_a_copy(vectors: dict) -> None:
    cache = QueryCache()
    cache.put(SCOPE, "chunking", ROWS)
    first = cache.get(SCOPE, "chunking")
    assert first is not None
    first.rows.clear()
    again = cache.get(SCOPE, "chunking")
    assert again is not None
    assert again.rows == ROWS


def test_no_scope_without_a_loaded_build(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(index, "get_handle", lambda: None)
    assert query_cache.scope("", 10, False, "") is None
    monkeypatch.setattr(index, "get_handle", lambda: SimpleNamespace(build_id=None))
    assert query_cache.scope("", 10, False, "") is None


def test_size_zero_switches_the_cache_off(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(index, "get_handle", lambda: SimpleNamespace(build_id="b"))
    monkeypatch.setattr(
        query_cache,
        "get_settings",
        lambda: SimpleNamespace(query_cache_size=0, query_cache_similarity=0.9),
    )
    assert query_cache.scope("", 10, False, "") is None


# --- search_rows -------------------------------------------------------------------------


@pytest.fixture
def served(monkeypatch: pytest.MonkeyPatch, vectors: dict) -> SimpleNamespace:
    """`search_rows` with a loaded build, a counted search core and captured telemetry."""
    state = SimpleNamespace(calls=0, lines=[], degraded=[], rows=ROWS)

    def core(query: str, domain: str, limit: int, tool: str, expand: bool):  # noqa: ANN202
        state.calls += 1
        return list(state.rows), list(state.degraded)

    monkeypatch.setattr(index, "get_handle", lambda: SimpleNamespace(build_id="build-1"))
    monkeypatch.setattr(ranking, "_search_rows", core)
    monkeypatch.setattr(corpus, "log_retrieval", lambda tool, **f: state.lines.append(f))
    monkeypatch.setattr(query_cache, "cache", QueryCache())
    return state


def test_a_repeated_search_is_served_from_the_cache_and_still_logged(
    served: SimpleNamespace,
) -> None:
    first = ranking.search_rows("What is chunking?")
    second = ranking.search_rows("what is chunking")
    assert first == second == (ROWS, [])
    assert served.calls == 1
    assert len(served.lines) == 1  # the core's own line is replaced by the stub here
    line = served.lines[0]
    assert line["cache"] == query_cache.EXACT
    assert line["top_paths"] == ["rag/chunking.md"]
    assert line["index_build"] == "build-1"


def test_a_search_that_finishes_on_a_replaced_build_does_not_touch_the_cache(
    served: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    ranking.search_rows("reranking")  # cached under build-1
    assert len(query_cache.cache) == 1
    real_core = ranking._search_rows

    def swap_then_answer(*args: object):  # noqa: ANN202
        monkeypatch.setattr(index, "get_handle", lambda: SimpleNamespace(build_id="build-2"))
        query_cache.cache.put(("build-2", "", 10, False, "", True), "primed", ROWS, pinned=True)
        return real_core(*args)

    monkeypatch.setattr(ranking, "_search_rows", swap_then_answer)
    ranking.search_rows("chunking")  # began on build-1, finished after the swap
    # The new build's primed entry is still there, and the stale rows were not stored.
    assert query_cache.cache.get(("build-2", "", 10, False, "", True), "primed") is not None
    assert query_cache.cache.get(("build-1", "", 10, False, "", True), "chunking") is None


def test_word_order_separates_two_questions(vectors: dict) -> None:
    assert query_cache.content_words("migrate sql to python") != query_cache.content_words(
        "migrate python to sql"
    )


def test_one_priming_per_build() -> None:
    cache = QueryCache()
    assert cache.claim_priming("build-1") is True
    assert cache.claim_priming("build-1") is False
    assert cache.claim_priming("build-2") is True


def test_degraded_and_empty_results_are_not_cached(served: SimpleNamespace) -> None:
    served.degraded = ["no_fts"]
    ranking.search_rows("chunking")
    ranking.search_rows("chunking")
    assert served.calls == 2
    served.degraded, served.rows = [], []
    ranking.search_rows("nothing matches")
    ranking.search_rows("nothing matches")
    assert served.calls == 4


def test_library_mode_never_caches(
    served: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(index, "get_handle", lambda: None)
    ranking.search_rows("chunking")
    ranking.search_rows("chunking")
    assert served.calls == 2
    assert len(query_cache.cache) == 0


# --- core questions ----------------------------------------------------------------------


def test_a_pinned_entry_survives_eviction_but_not_a_new_build(
    vectors: dict, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        query_cache,
        "get_settings",
        lambda: SimpleNamespace(query_cache_size=1, query_cache_similarity=0.9),
    )
    cache = QueryCache()
    cache.put(SCOPE, "core question", ROWS, pinned=True)
    cache.put(SCOPE, "one", ROWS)
    cache.put(SCOPE, "two", ROWS)
    assert cache.get(SCOPE, "core question") is not None
    assert cache.get(SCOPE, "one") is None
    cache.put(SCOPE, "core question", ROWS)  # an ordinary repeat keeps the pin
    cache.put(SCOPE, "three", ROWS)
    assert cache.get(SCOPE, "core question") is not None
    cache.put(("build-2", *SCOPE[1:]), "four", ROWS)
    assert cache.get(SCOPE, "core question") is None


def test_core_queries_skips_comments_and_blank_lines(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(corpus, "WIKI_DIR", tmp_path)
    assert query_cache.core_queries() == []
    (tmp_path / query_cache.CORE_QUERIES_FILE).write_text("# note\n\nprompt caching\n  chunking \n")
    assert query_cache.core_queries() == ["prompt caching", "chunking"]


def test_priming_stores_each_core_query_under_every_tool_scope(
    served: SimpleNamespace, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(corpus, "WIKI_DIR", tmp_path)
    (tmp_path / query_cache.CORE_QUERIES_FILE).write_text("prompt caching\nchunking\n")
    assert ranking.prime_cache() == 2 * len(ranking.PRIMED_SCOPES)
    assert served.calls == 2 * len(ranking.PRIMED_SCOPES)
    assert query_cache.cache.primed_build == "build-1"
    # The chat agent's wiki search (limit 8) is now a hit on the first ask.
    ranking.search_rows("prompt caching", limit=8, tool="agent_search")
    assert served.calls == 2 * len(ranking.PRIMED_SCOPES)
    assert served.lines[-1]["cache"] == query_cache.EXACT


def test_priming_is_a_no_op_without_a_loaded_build(
    served: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(index, "get_handle", lambda: None)
    assert ranking.prime_cache() == 0
    assert served.calls == 0
