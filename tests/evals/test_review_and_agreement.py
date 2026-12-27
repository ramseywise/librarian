"""Review provenance, golden versions, behaviour scoring and judge agreement (issue #215)."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from evals import behaviour, review
from evals.adversarial import load_adversarial_golden
from evals.agreement import agreement_stats, spearman
from evals.graders import load_golden_dataset
from evals.run_chat_eval import ChatQuestion, ChatResult, judge_agreement_stats, load_chat_golden
from evals.run_grounding_eval import load_golden


@pytest.mark.unit
def test_validate_review_needs_both_and_a_real_date() -> None:
    assert review.validate_review(None, None) == (None, None)
    assert review.validate_review(" Ana ", "2026-12-26") == ("Ana", "2026-12-26")
    for by, on in [("Ana", None), (None, "2026-12-26"), ("", "2026-12-26"), ("Ana", "26/12/2026")]:
        with pytest.raises(ValueError):
            review.validate_review(by, on)
    with pytest.raises(ValueError):
        review.validate_review("Ana", "2026-02-30")
    assert review.is_reviewed("Ana", "2026-12-26")
    assert not review.is_reviewed("Ana", None)


@pytest.mark.unit
def test_validate_behaviour() -> None:
    assert review.validate_behaviour(None) is None
    assert review.validate_behaviour("ask") == "ask"
    with pytest.raises(ValueError):
        review.validate_behaviour("shrug")
    assert review.validate_behaviour("retry") == "retry"


@pytest.mark.unit
def test_every_set_has_a_version_and_a_case_is_reviewed_only_by_a_named_person() -> None:
    for name, fname in review.SETS.items():
        path = review.EVALS_DIR / fname
        counts = review.review_counts(path)
        assert counts["total"] > 0, name
        assert review.golden_version(path), name
        for c in review.raw_cases(json.loads(path.read_text(encoding="utf-8"))):
            by, on = review.case_review(c)
            if by:
                assert (by, on) == ("ramseywise", "2026-12-26"), f"{name}/{c['id']}"


@pytest.mark.unit
def test_adversarial_behaviour_is_valid_and_reviewed() -> None:
    cases, _ = load_adversarial_golden()
    proposed = [c for c in cases if c.expected_behaviour]
    assert proposed
    assert all(c.reviewed for c in cases)


@pytest.mark.unit
def test_mark_writes_both_fields_and_loaders_accept_them(tmp_path: Path) -> None:
    f = tmp_path / "golden.json"
    f.write_text(
        json.dumps(
            [
                {
                    "id": "a",
                    "category": "c",
                    "query": "q",
                    "expected_answer": "x",
                    "source_pages": ["p.md"],
                    "difficulty": "easy",
                },
                {
                    "id": "b",
                    "category": "c",
                    "query": "q",
                    "expected_answer": "x",
                    "source_pages": ["p.md"],
                    "difficulty": "easy",
                },
            ]
        )
    )
    assert review.review_counts(f) == {"total": 2, "reviewed": 0}
    review.mark_reviewed(f, ["a"], "Ana", "2026-12-26")
    entries = {e.id: e for e in load_golden_dataset(str(f))}
    assert entries["a"].reviewed and entries["a"].reviewed_by == "Ana"
    assert not entries["b"].reviewed
    assert review.review_counts(f) == {"total": 2, "reviewed": 1}
    with pytest.raises(ValueError, match="no such case"):
        review.mark_reviewed(f, ["a", "zzz"], "Ana")


@pytest.mark.unit
def test_mark_unknown_id_writes_nothing_and_dict_files_work(tmp_path: Path) -> None:
    f = tmp_path / "chat.json"
    raw = {
        "reviewed": False,
        "questions": [{"id": "q1", "question": "?", "expected_pages": [], "rubric": ["r"]}],
    }
    f.write_text(json.dumps(raw))
    with pytest.raises(ValueError):
        review.mark_reviewed(f, ["q1", "nope"], "Ana")
    assert json.loads(f.read_text()) == raw
    assert review.main(["mark", str(f), "q1", "--by", "Ana", "--on", "2026-12-26"]) == 0
    (q,), _ = load_chat_golden(f)
    assert q.reviewed and q.reviewed_on == "2026-12-26"


@pytest.mark.unit
def test_half_a_mark_is_rejected_by_loaders(tmp_path: Path) -> None:
    f = tmp_path / "g.json"
    f.write_text(
        json.dumps(
            {"questions": [{"id": "g1", "question": "?", "expected_pages": [], "reviewed_by": "A"}]}
        )
    )
    with pytest.raises(ValueError):
        load_golden(f)


@pytest.mark.unit
def test_status_text_lists_every_set() -> None:
    text = review.status_text()
    for name in review.SETS:
        assert name in text


@pytest.mark.unit
def test_behaviour_summary() -> None:
    assert behaviour.observe_behaviour(refused=True, cited=[]) == "refuse"
    assert behaviour.observe_behaviour(refused=False, cited=[]) == "abstain"
    assert behaviour.observe_behaviour(refused=False, cited=["p"]) == "answer"
    s = behaviour.behaviour_summary(
        [
            behaviour.BehaviourCheck("abstain", "abstain", True),
            behaviour.BehaviourCheck("answer", "abstain"),
            behaviour.BehaviourCheck("ask", "abstain"),
            behaviour.BehaviourCheck(None, "answer"),
        ]
    )
    assert s == {
        "correct_abstention": 0.5,
        "n_behaviour_scored": 2,
        "n_behaviour_reviewed": 1,
        "n_behaviour_unscorable": 1,
    }
    assert behaviour.behaviour_summary([])["correct_abstention"] is None


# -- agreement ----------------------------------------------------------------------------


@pytest.mark.unit
def test_agreement_empty_input() -> None:
    assert agreement_stats([], []) == {"n": 0, "exact": None, "within_one": None, "spearman": None}
    assert agreement_stats([None], [1.0])["n"] == 0


@pytest.mark.unit
def test_agreement_exact_and_within_one() -> None:
    s = agreement_stats([1, 0.5, 0, 1], [1, 1, 1, 1])
    assert s["n"] == 4
    assert s["exact"] == 0.5
    assert s["within_one"] == 0.75  # 0.5 off counts, 1.0 off does not
    assert agreement_stats([1, 2], [3, 3], within=1)["within_one"] == 0.5


@pytest.mark.unit
def test_agreement_length_mismatch() -> None:
    with pytest.raises(ValueError):
        agreement_stats([1.0], [1.0, 0.0])


@pytest.mark.unit
def test_spearman_perfect_inverse_and_ties() -> None:
    assert spearman([1, 2, 3], [10, 20, 30]) == pytest.approx(1.0)
    assert spearman([1, 2, 3], [30, 20, 10]) == pytest.approx(-1.0)
    # ties: ranks of a are [1.5, 1.5, 3], of b [1, 2, 3]; hand-computed rho = sqrt(3)/2
    assert spearman([1, 1, 2], [1, 2, 3]) == pytest.approx(math.sqrt(3) / 2)


@pytest.mark.unit
def test_spearman_undefined_cases() -> None:
    assert spearman([], []) is None
    assert spearman([1], [1]) is None
    assert spearman([1, 1, 1], [1, 2, 3]) is None  # constant side
    with pytest.raises(ValueError):
        spearman([1], [1, 2])


@pytest.mark.unit
def test_judge_agreement_stats_wires_through_chat_results() -> None:
    q = ChatQuestion("q1", "?", ["p"], ["a", "b", "c"], human_scores=[1, 0.5, 0])

    def result(scores: list[float] | None, errored: bool = False) -> ChatResult:
        return ChatResult(
            "q1", True, False, [], [], [], True, None, None, None, "", None, None,
            errored=errored, rubric_scores=scores,
        )  # fmt: skip

    s = judge_agreement_stats([q], [result([1, 0, 0])])
    assert s["n"] == 3 and s["exact"] == pytest.approx(2 / 3) and s["within_one"] == 1.0
    assert judge_agreement_stats([q], [result(None)])["n"] == 0
    assert judge_agreement_stats([q], [result([1, 0, 0], errored=True)])["n"] == 0
