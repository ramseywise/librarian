"""The `cross-encoder*` experiments: reordering, the blend, and what a model failure does.

The model is never loaded here: `scores` is replaced, so these run offline.
"""

from __future__ import annotations

import pytest

from librarian.retrieval import cross_encoder


def row(path: str, score: float, content: str = "body") -> tuple:
    return (path, path.title(), "rag", f"about {path}", content, 0, score)


RANKED = [row("a", 0.9), row("b", 0.6), row("c", 0.3)]


def fake_scores(values: list[float], seen: list | None = None):  # noqa: ANN201
    def scores(query: str, passages: list[str]) -> list[float]:
        if seen is not None:
            seen.append((query, passages))
        return values

    return scores


@pytest.mark.parametrize(
    ("variant", "expected"),
    [
        ("", ""),
        ("hybrid-union", ""),
        ("cross-encoder", "cross-encoder"),
        ("ranking=cross-encoder;prompt=v2", "cross-encoder"),
        ("cross-encoder-blend", "cross-encoder-blend"),
    ],
)
def test_mode_reads_the_variant_string(variant: str, expected: str) -> None:
    assert cross_encoder.mode(variant) == expected


def test_the_model_alone_sets_the_order(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cross_encoder, "scores", fake_scores([-4.0, 1.0, 6.0]))
    out = cross_encoder.reorder("q", RANKED, 3, cross_encoder.CROSS_ENCODER_EXPERIMENT)
    assert [r[0] for r in out] == ["c", "b", "a"]
    assert all(len(r) == 7 and 0.0 < r[6] < 1.0 for r in out)
    assert out[0][6] > out[1][6] > out[2][6]


def test_the_blend_keeps_a_page_the_first_stage_is_sure_of(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The model slightly prefers b; the first stage strongly prefers a. The mean keeps a first.
    monkeypatch.setattr(cross_encoder, "scores", fake_scores([0.8, 1.0, 0.0]))
    alone = cross_encoder.reorder("q", RANKED, 3, cross_encoder.CROSS_ENCODER_EXPERIMENT)
    blend = cross_encoder.reorder("q", RANKED, 3, cross_encoder.CROSS_ENCODER_BLEND_EXPERIMENT)
    assert [r[0] for r in alone] == ["b", "a", "c"]
    assert [r[0] for r in blend] == ["a", "b", "c"]


def test_the_cut_comes_after_the_reorder(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cross_encoder, "scores", fake_scores([0.0, 0.0, 9.0]))
    out = cross_encoder.reorder("q", RANKED, 1, cross_encoder.CROSS_ENCODER_EXPERIMENT)
    assert [r[0] for r in out] == ["c"]


def test_equal_scores_keep_the_first_stage_order(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cross_encoder, "scores", fake_scores([1.0, 1.0, 1.0]))
    out = cross_encoder.reorder("q", RANKED, 3, cross_encoder.CROSS_ENCODER_EXPERIMENT)
    assert [r[0] for r in out] == ["a", "b", "c"]


def test_a_model_failure_leaves_the_blended_order(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(query: str, passages: list[str]) -> list[float]:
        raise RuntimeError("no model")

    monkeypatch.setattr(cross_encoder, "scores", boom)
    out = cross_encoder.reorder("q", RANKED, 2, cross_encoder.CROSS_ENCODER_EXPERIMENT)
    assert out == RANKED[:2]


def test_one_candidate_needs_no_model(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cross_encoder, "scores", fake_scores([]))
    assert cross_encoder.reorder("q", RANKED[:1], 5, "cross-encoder") == RANKED[:1]


def test_the_passage_is_title_summary_and_body_without_frontmatter(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list = []
    monkeypatch.setattr(cross_encoder, "scores", fake_scores([1.0, 0.0], seen))
    rows = [
        row("a", 0.9, "---\ntitle: A\ntags: [rag]\n---\n\n# A\n\n" + "word " * 2000),
        row("b", 0.5),
    ]
    cross_encoder.reorder("the question", rows, 2, "cross-encoder")
    query, passages = seen[0]
    assert query == "the question"
    assert passages[0].startswith("A. about a\n\n# A")
    assert "tags:" not in passages[0]
    assert len(passages[0]) == cross_encoder.PASSAGE_CHARS
