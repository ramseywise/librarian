"""The `cross-encoder*` experiments: reordering, the blend, and what a model failure does.

The model is never loaded here: `scores` is replaced, so these run offline.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from librarian.config import Settings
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


@pytest.mark.parametrize(
    ("setting", "expected"),
    [
        ("cross-encoder-blend", "cross-encoder-blend"),
        ("Cross-Encoder", "cross-encoder"),
        ("none", ""),
        ("", ""),
        ("something-else", ""),
    ],
)
def test_without_an_experiment_the_setting_decides(
    monkeypatch: pytest.MonkeyPatch, setting: str, expected: str
) -> None:
    monkeypatch.setattr(cross_encoder, "get_settings", lambda: SimpleNamespace(reranker=setting))
    assert cross_encoder.mode("") == expected
    assert cross_encoder.mode("hybrid-union") == expected


def test_the_blend_is_the_shipped_default() -> None:
    assert Settings.model_fields["reranker"].default == "cross-encoder-blend"


def test_a_failed_load_is_not_tried_again(monkeypatch: pytest.MonkeyPatch) -> None:
    sentence_transformers = pytest.importorskip("sentence_transformers")
    loads = []

    def boom(name: str, **kwargs: object) -> None:
        loads.append(kwargs)
        raise OSError("no route to the model hub")

    monkeypatch.setattr(sentence_transformers, "CrossEncoder", boom)
    monkeypatch.setattr(cross_encoder, "_model", None)
    monkeypatch.setattr(cross_encoder, "LOAD_ERROR", "")
    for _ in range(3):
        out = cross_encoder.reorder("q", RANKED, 2, cross_encoder.CROSS_ENCODER_BLEND_EXPERIMENT)
        assert [r[0] for r in out] == ["a", "b"]  # first-stage order, cut to the limit
    # One attempt at a load: the copy on disk, then the download.
    assert loads == [{"local_files_only": True}, {}]
    assert "no route" in cross_encoder.LOAD_ERROR


def test_the_copy_on_disk_is_loaded_without_asking_the_hub(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sentence_transformers = pytest.importorskip("sentence_transformers")
    loads = []

    def load(name: str, **kwargs: object) -> str:
        loads.append(kwargs)
        return "model"

    monkeypatch.setattr(sentence_transformers, "CrossEncoder", load)
    monkeypatch.setattr(cross_encoder, "_model", None)
    monkeypatch.setattr(cross_encoder, "LOAD_ERROR", "")
    assert cross_encoder.get_model() == "model"
    assert loads == [{"local_files_only": True}]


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


def test_the_blend_reports_an_absolute_score_that_never_rises(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A query nothing answers: every logit is very negative. The best row must not score near 1.
    monkeypatch.setattr(cross_encoder, "scores", fake_scores([-9.0, -8.0, -10.0]))
    out = cross_encoder.reorder("q", RANKED, 3, cross_encoder.CROSS_ENCODER_BLEND_EXPERIMENT)
    scores = [r[6] for r in out]
    assert scores[0] < 0.5
    assert scores == sorted(scores, reverse=True)
    # A query the top row answers: high first-stage score and a high logit.
    monkeypatch.setattr(cross_encoder, "scores", fake_scores([8.0, -8.0, -10.0]))
    out = cross_encoder.reorder("q", RANKED, 3, cross_encoder.CROSS_ENCODER_BLEND_EXPERIMENT)
    assert out[0][0] == "a"
    assert out[0][6] > 0.9


def test_a_failure_while_scoring_is_reported_to_the_caller(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(query: str, passages: list[str]) -> list[float]:
        raise MemoryError("out of memory")

    monkeypatch.setattr(cross_encoder, "scores", boom)
    failures: list[str] = []
    out = cross_encoder.reorder(
        "q", RANKED, 2, cross_encoder.CROSS_ENCODER_BLEND_EXPERIMENT, failures
    )
    assert [r[0] for r in out] == ["a", "b"]
    assert failures == ["MemoryError"]


def test_fewer_candidates_are_read_but_never_fewer_than_the_limit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[int] = []

    def count(query: str, passages: list[str]) -> list[float]:
        seen.append(len(passages))
        return [0.0] * len(passages)

    monkeypatch.setattr(cross_encoder, "scores", count)
    monkeypatch.setattr(cross_encoder, "CANDIDATES", 2)
    assert len(cross_encoder.reorder("q", RANKED, 1, cross_encoder.CROSS_ENCODER_EXPERIMENT)) == 1
    assert len(cross_encoder.reorder("q", RANKED, 3, cross_encoder.CROSS_ENCODER_EXPERIMENT)) == 3
    assert seen == [2, 3]
