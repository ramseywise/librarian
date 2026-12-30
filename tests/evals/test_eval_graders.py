"""Unit tests for evals/graders.py — retrieval and answer quality graders.

All tests are deterministic; no LLM calls, no live servers.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from evals.graders import (
    AnswerGrader,
    GoldenEntry,
    RetrievalGrader,
    RetrievalResult,
    _tfidf_cosine,
    _token_overlap,
    load_golden_dataset,
)

GOLDEN_PATH = Path(__file__).parents[2] / "evals" / "golden_dataset.json"


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _make_entry(
    *,
    id: str = "test-001",
    category: str = "retrieval",
    query: str = "What is RRF?",
    expected_answer: str = "RRF combines ranked lists by position.",
    source_pages: list[str] | None = None,
    difficulty: str = "easy",
) -> GoldenEntry:
    return GoldenEntry(
        id=id,
        category=category,
        query=query,
        expected_answer=expected_answer,
        source_pages=source_pages or ["data/wiki/rag/reciprocal-rank-fusion.md"],
        difficulty=difficulty,
    )


# ---------------------------------------------------------------------------
# Golden dataset schema tests
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_golden_dataset_loads() -> None:
    entries = load_golden_dataset(str(GOLDEN_PATH))
    # 125 since 2026-11-10: the 25 entries whose source pages went private (patterns, meta,
    # projects, interview) moved to the gitignored evals/private/golden_dataset.json.
    # 146 since 2026-12-28: 20 holdout entries (#304), reported but never gated or tuned on.
    assert len(entries) == 146, f"expected 146 entries, got {len(entries)}"
    assert sum(e.split == "holdout" for e in entries) == 20
    assert sum(e.negative for e in entries) == 10
    assert (
        sum(len(e.source_pages) > 1 for e in entries) >= 12
    )  # 3 lost a private page; mcp-003 and s2-081 became single-page in the #215 review


@pytest.mark.unit
def test_golden_dataset_required_fields() -> None:
    entries = load_golden_dataset(str(GOLDEN_PATH))
    for e in entries:
        assert e.id, f"missing id in {e}"
        assert e.query, f"missing query in entry {e.id}"
        if e.negative:
            continue
        assert e.expected_answer, f"missing expected_answer in entry {e.id}"
        assert e.source_pages, f"missing source_pages in entry {e.id}"
        assert e.category, f"missing category in entry {e.id}"
        assert e.difficulty in {"easy", "medium", "hard"}, (
            f"invalid difficulty '{e.difficulty}' in entry {e.id}"
        )


@pytest.mark.unit
def test_golden_dataset_ids_unique() -> None:
    entries = load_golden_dataset(str(GOLDEN_PATH))
    ids = [e.id for e in entries]
    assert len(ids) == len(set(ids)), "duplicate IDs in golden dataset"


@pytest.mark.unit
def test_golden_dataset_source_pages_reference_wiki() -> None:
    entries = load_golden_dataset(str(GOLDEN_PATH))
    for e in entries:
        for page in e.source_pages:
            assert page.startswith("data/wiki/"), (
                f"source_page '{page}' in entry {e.id} must start with 'data/wiki/'"
            )


@pytest.mark.unit
def test_golden_dataset_category_distribution() -> None:
    entries = load_golden_dataset(str(GOLDEN_PATH))
    from collections import Counter

    cats = Counter(e.category for e in entries)
    # Sanity: all entries have a recognisable category
    valid = {"retrieval", "memory", "architecture", "patterns", "eval", "infra", "meta", "negative"}
    valid |= {d.name for d in (Path(__file__).parents[2] / "data/wiki").iterdir() if d.is_dir()}
    for cat in cats:
        assert cat in valid, f"unknown category '{cat}'"
    # At least 3 distinct categories
    assert len(cats) >= 3, f"expected >= 3 categories, got {cats}"


@pytest.mark.unit
def test_golden_dataset_difficulty_distribution() -> None:
    entries = load_golden_dataset(str(GOLDEN_PATH))
    from collections import Counter

    diff = Counter(e.difficulty for e in entries)
    assert "easy" in diff
    assert "medium" in diff
    assert "hard" in diff


@pytest.mark.unit
@pytest.mark.parametrize(
    ("filename", "root"),
    [
        ("golden_wiki_uniform.json", "data/wiki/"),
        ("golden_courses.json", "data/courses/"),
        ("golden_multihop.json", "data/wiki/"),
        ("golden_dataset.json", "data/wiki/"),
    ],
)
def test_arm_golden_sets_point_at_real_public_pages(filename: str, root: str) -> None:
    repo_root = Path(__file__).parents[2]
    entries = load_golden_dataset(str(GOLDEN_PATH.parent / filename))
    assert len({e.id for e in entries}) == len(entries)
    for e in entries:
        if e.negative:
            assert not e.source_pages, e.id
            continue
        assert e.source_pages
        for page in e.source_pages:
            assert page.startswith(root), page
            assert "/private/" not in page, e.id
            assert (repo_root / page).exists(), page


@pytest.mark.unit
def test_every_arm_with_its_own_set_is_gated() -> None:
    from evals.run_eval import ARM_DATASETS, LIVE_ARM_FLOORS, _resolve_dataset_path

    for arm, filename in ARM_DATASETS.items():
        assert _resolve_dataset_path(None, arm).name == filename
        assert LIVE_ARM_FLOORS[arm]["hit_rate"] > 0
        assert LIVE_ARM_FLOORS[arm]["mrr"] > 0
    # graph runs on the default set and has no set of its own
    assert LIVE_ARM_FLOORS["graph"]["hit_rate"] > 0
    assert LIVE_ARM_FLOORS["multihop"]["mrr"] > 0


@pytest.mark.unit
def test_negatives_do_not_count_in_hit_rate_and_are_graded_by_score() -> None:
    pos = GoldenEntry("p", "x", "q", "a", ["data/wiki/a.md"], "easy")
    neg = GoldenEntry("n", "negative", "q", "", [], "hard", negative=True)
    low = [RetrievalResult(page_path="data/wiki/z.md", score=0.4)]
    high = [RetrievalResult(page_path="data/wiki/z.md", score=0.9)]
    grader = RetrievalGrader()
    hit, mrr, _, results = grader.grade_batch(
        [pos, neg], [[RetrievalResult(page_path="data/wiki/a.md", score=1.0)], high]
    )
    assert (hit, mrr, len(results)) == (1.0, 1.0, 1)
    assert grader.grade_negatives([pos, neg], [[], low], 0.62) == (1, 1.0)
    assert grader.grade_negatives([pos, neg], [[], high], 0.62) == (1, 0.0)
    assert grader.grade_negatives([pos], [[]], 0.62) == (0, None)


@pytest.mark.unit
def test_golden_dataset_source_pages_exist_in_wiki() -> None:
    """Each source_page path must exist under data/wiki/ in the repo.

    This is the domain-truth gate: Q&A pairs must be grounded in real pages.
    """
    repo_root = Path(__file__).parents[2]
    entries = load_golden_dataset(str(GOLDEN_PATH))
    missing: list[str] = []
    for e in entries:
        for page in e.source_pages:
            full = repo_root / page
            if not full.exists():
                missing.append(f"{e.id}: {page}")

    assert not missing, "Golden dataset references non-existent wiki pages:\n  " + "\n  ".join(
        missing
    )


# ---------------------------------------------------------------------------
# RetrievalGrader tests
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_retrieval_grader_hit_exact_match() -> None:
    grader = RetrievalGrader()
    entry = _make_entry(source_pages=["data/wiki/rag/reciprocal-rank-fusion.md"])
    retrieved = [RetrievalResult("data/wiki/rag/reciprocal-rank-fusion.md", score=0.9)]
    result = grader.grade_entry(entry, retrieved)
    assert result.hit is True
    assert result.reciprocal_rank == pytest.approx(1.0)


@pytest.mark.unit
def test_retrieval_grader_hit_suffix_match() -> None:
    grader = RetrievalGrader()
    entry = _make_entry(source_pages=["data/wiki/rag/reciprocal-rank-fusion.md"])
    # Retrieved path has a leading slash — should still match
    retrieved = [RetrievalResult("/data/wiki/rag/reciprocal-rank-fusion.md", score=0.9)]
    result = grader.grade_entry(entry, retrieved)
    assert result.hit is True


@pytest.mark.unit
def test_retrieval_grader_miss() -> None:
    grader = RetrievalGrader()
    entry = _make_entry(source_pages=["data/wiki/rag/reciprocal-rank-fusion.md"])
    retrieved = [RetrievalResult("data/wiki/rag/rag-reranking.md", score=0.8)]
    result = grader.grade_entry(entry, retrieved)
    assert result.hit is False
    assert result.reciprocal_rank == pytest.approx(0.0)


@pytest.mark.unit
def test_retrieval_grader_mrr_rank_2() -> None:
    grader = RetrievalGrader()
    entry = _make_entry(source_pages=["data/wiki/rag/reciprocal-rank-fusion.md"])
    retrieved = [
        RetrievalResult("data/wiki/rag/rag-reranking.md", score=0.9),
        RetrievalResult("data/wiki/rag/reciprocal-rank-fusion.md", score=0.8),
        RetrievalResult("data/wiki/rag/crag-retry-logic.md", score=0.7),
    ]
    result = grader.grade_entry(entry, retrieved)
    assert result.hit is True
    assert result.reciprocal_rank == pytest.approx(1 / 2)


@pytest.mark.unit
def test_retrieval_grader_multi_expected_pages() -> None:
    grader = RetrievalGrader()
    entry = _make_entry(
        source_pages=[
            "data/wiki/rag/reciprocal-rank-fusion.md",
            "data/wiki/rag/rag-retrieval-strategies.md",
        ]
    )
    # Only the second expected page appears, at rank 3
    retrieved = [
        RetrievalResult("data/wiki/rag/rag-reranking.md", score=0.9),
        RetrievalResult("data/wiki/rag/crag-retry-logic.md", score=0.8),
        RetrievalResult("data/wiki/rag/rag-retrieval-strategies.md", score=0.7),
    ]
    result = grader.grade_entry(entry, retrieved)
    assert result.hit is True
    assert result.reciprocal_rank == pytest.approx(1 / 3)


@pytest.mark.unit
def test_retrieval_grader_empty_retrieved() -> None:
    grader = RetrievalGrader()
    entry = _make_entry()
    result = grader.grade_entry(entry, [])
    assert result.hit is False
    assert result.reciprocal_rank == pytest.approx(0.0)


@pytest.mark.unit
def test_retrieval_grader_batch_hit_rate_and_mrr() -> None:
    grader = RetrievalGrader()
    entries = [
        _make_entry(id="e1", source_pages=["data/wiki/rag/a.md"]),
        _make_entry(id="e2", source_pages=["data/wiki/rag/b.md"]),
        _make_entry(id="e3", source_pages=["data/wiki/rag/c.md"]),
    ]
    retrieved = [
        [RetrievalResult("data/wiki/rag/a.md")],  # rank-1 hit
        [RetrievalResult("data/wiki/rag/x.md"), RetrievalResult("data/wiki/rag/b.md")],  # rank-2
        [RetrievalResult("data/wiki/rag/x.md")],  # miss
    ]
    hit_rate, mrr, mean_recall, results = grader.grade_batch(entries, retrieved)
    assert hit_rate == pytest.approx(2 / 3)
    assert mrr == pytest.approx((1.0 + 0.5 + 0.0) / 3)
    assert mean_recall == pytest.approx(2 / 3)  # single-page entries: recall == hit
    assert len(results) == 3


@pytest.mark.unit
def test_expected_set_recall_partial_coverage() -> None:
    """2 expected, 1 retrieved → recall 0.5 while hit stays True.

    This is the divergence hit-rate can't see: a multi-page entry is a 'hit'
    the moment any one expected page appears, but expected-set recall keeps
    penalising the missing pages — the metric the graph arm is meant to move.
    """
    grader = RetrievalGrader()
    entry = _make_entry(
        source_pages=[
            "data/wiki/rag/reciprocal-rank-fusion.md",
            "data/wiki/rag/rag-retrieval-strategies.md",
        ]
    )
    retrieved = [
        RetrievalResult("data/wiki/rag/rag-retrieval-strategies.md", score=0.9),
        RetrievalResult("data/wiki/rag/unrelated.md", score=0.8),
    ]
    result = grader.grade_entry(entry, retrieved)
    assert result.hit is True
    assert result.expected_set_recall == pytest.approx(0.5)


@pytest.mark.unit
def test_expected_set_recall_full_and_empty() -> None:
    grader = RetrievalGrader()
    entry = _make_entry(source_pages=["data/wiki/rag/a.md", "data/wiki/rag/b.md"])
    full = grader.grade_entry(
        entry,
        [RetrievalResult("data/wiki/rag/b.md"), RetrievalResult("data/wiki/rag/a.md")],
    )
    assert full.expected_set_recall == pytest.approx(1.0)

    empty = grader.grade_entry(entry, [])
    assert empty.expected_set_recall == pytest.approx(0.0)


# ---------------------------------------------------------------------------
# AnswerGrader — token_overlap tests
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_token_overlap_identical() -> None:
    assert _token_overlap("the quick brown fox", "the quick brown fox") == pytest.approx(1.0)


@pytest.mark.unit
def test_token_overlap_disjoint() -> None:
    assert _token_overlap("apple banana", "dog cat") == pytest.approx(0.0)


@pytest.mark.unit
def test_token_overlap_partial() -> None:
    # "a b c" vs "a b d" — shared: {a, b}, union: {a, b, c, d} → 0.5
    score = _token_overlap("a b c", "a b d")
    assert score == pytest.approx(0.5)


@pytest.mark.unit
def test_token_overlap_case_insensitive() -> None:
    assert _token_overlap("RRF Fusion", "rrf fusion") == pytest.approx(1.0)


@pytest.mark.unit
def test_token_overlap_both_empty() -> None:
    assert _token_overlap("", "") == pytest.approx(1.0)


@pytest.mark.unit
def test_token_overlap_one_empty() -> None:
    assert _token_overlap("something", "") == pytest.approx(0.0)


# ---------------------------------------------------------------------------
# AnswerGrader — semantic_similarity tests
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_tfidf_cosine_identical() -> None:
    score = _tfidf_cosine("rrf combines ranked lists", "rrf combines ranked lists")
    assert score == pytest.approx(1.0, abs=1e-6)


@pytest.mark.unit
def test_tfidf_cosine_disjoint() -> None:
    score = _tfidf_cosine("apple banana cherry", "dog elephant fox")
    assert score == pytest.approx(0.0, abs=1e-6)


@pytest.mark.unit
def test_tfidf_cosine_similar_higher_than_disjoint() -> None:
    similar = _tfidf_cosine(
        "RRF combines ranked lists by position",
        "RRF merges ranked lists using rank positions",
    )
    unrelated = _tfidf_cosine(
        "RRF combines ranked lists by position",
        "deep neural networks learn representations",
    )
    assert similar > unrelated


@pytest.mark.unit
def test_tfidf_cosine_both_empty() -> None:
    assert _tfidf_cosine("", "") == pytest.approx(1.0)


# ---------------------------------------------------------------------------
# AnswerGrader — grade_entry and grade_batch
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_answer_grader_perfect_score() -> None:
    grader = AnswerGrader()
    entry = _make_entry(expected_answer="RRF combines ranked lists by position.")
    result = grader.grade_entry(entry, "RRF combines ranked lists by position.")
    assert result.token_overlap == pytest.approx(1.0)
    assert result.semantic_similarity == pytest.approx(1.0, abs=1e-6)
    assert result.entry_id == entry.id


@pytest.mark.unit
def test_answer_grader_empty_candidate() -> None:
    grader = AnswerGrader()
    entry = _make_entry(expected_answer="Some answer with content.")
    result = grader.grade_entry(entry, "")
    assert result.token_overlap == pytest.approx(0.0)
    assert result.semantic_similarity == pytest.approx(0.0)


@pytest.mark.unit
def test_answer_grader_partial_overlap() -> None:
    grader = AnswerGrader()
    entry = _make_entry(expected_answer="RRF uses rank position not raw scores.")
    result = grader.grade_entry(entry, "RRF uses rank position for fusion.")
    # Some shared terms → scores > 0
    assert result.token_overlap > 0.0
    assert result.semantic_similarity > 0.0


@pytest.mark.unit
def test_answer_grader_batch_lengths_match() -> None:
    grader = AnswerGrader()
    entries = [_make_entry(id=f"e{i}") for i in range(5)]
    candidates = ["answer " * (i + 1) for i in range(5)]
    mean_overlap, mean_sim, results = grader.grade_batch(entries, candidates)
    assert len(results) == 5
    assert 0.0 <= mean_overlap <= 1.0
    assert 0.0 <= mean_sim <= 1.0


@pytest.mark.unit
def test_answer_grader_batch_mean_on_identical() -> None:
    grader = AnswerGrader()
    answer = "The cross-encoder reranker scores pairs using sigmoid normalisation."
    entries = [_make_entry(id=f"e{i}", expected_answer=answer) for i in range(4)]
    candidates = [answer] * 4
    mean_overlap, mean_sim, _ = grader.grade_batch(entries, candidates)
    assert mean_overlap == pytest.approx(1.0)
    assert mean_sim == pytest.approx(1.0, abs=1e-6)


# ---------------------------------------------------------------------------
# Oracle baseline: run_eval produces scores at or above floors
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_oracle_eval_passes_floors() -> None:
    from evals.run_eval import HIT_RATE_FLOOR, MRR_FLOOR, run

    report = run()
    assert report.hit_rate >= HIT_RATE_FLOOR, (
        f"hit_rate {report.hit_rate:.3f} below floor {HIT_RATE_FLOOR}"
    )
    assert report.mean_reciprocal_rank >= MRR_FLOOR, (
        f"MRR {report.mean_reciprocal_rank:.3f} below floor {MRR_FLOOR}"
    )
    assert report.n_entries == 116  # 126 dev entries minus the 10 negatives
    assert report.n_holdout == 20  # reported beside the gated numbers, never in them
