"""The saved eval baseline records the floors the run was gated on (#257 item 2)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from evals import run_eval
from evals.graders import EvalReport, RetrievalResult, load_golden_dataset


def _report() -> EvalReport:
    return EvalReport(
        hit_rate=0.78,
        mean_reciprocal_rank=0.66,
        mean_expected_set_recall=0.5,
        mean_token_overlap=0.5,
        mean_semantic_similarity=0.5,
        n_entries=10,
    )


@pytest.fixture
def dataset(tmp_path: Path) -> Path:
    p = tmp_path / "golden.json"
    p.write_text("[]")
    return p


def test_live_baseline_holds_the_arms_own_floors(
    tmp_path: Path, dataset: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(run_eval, "_edge_count", lambda: 0)
    floors = run_eval.LIVE_ARM_FLOORS["nofts"]
    assert floors != {"hit_rate": run_eval.HIT_RATE_FLOOR, "mrr": run_eval.MRR_FLOOR}
    path = run_eval._save_baseline(
        _report(),
        tmp_path,
        prefix="live-nofts",
        arm="nofts",
        dataset_file=dataset,
        floors=floors,
    )
    data = json.loads(path.read_text())
    assert data["arm"] == "nofts"
    assert data["floors"] == floors


def test_report_only_arm_records_no_floors(
    tmp_path: Path, dataset: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(run_eval, "_edge_count", lambda: 0)
    path = run_eval._save_baseline(
        _report(), tmp_path, prefix="live-lex", arm="lex", dataset_file=dataset, floors=None
    )
    assert json.loads(path.read_text())["floors"] is None


def _graded_report() -> EvalReport:
    from evals.graders import RetrievalGraderResult

    def res(i: str, rr: float) -> RetrievalGraderResult:
        return RetrievalGraderResult(
            entry_id=i,
            hit=rr > 0,
            reciprocal_rank=rr,
            expected_set_recall=1.0,
            retrieved_paths=[],
            expected_paths=[],
        )

    report = _report()
    report.retrieval_results = [res("a", 1.0), res("b", 1 / 3), res("c", 0.0)]
    return report


def test_baseline_records_per_case_ranks(
    tmp_path: Path, dataset: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(run_eval, "_edge_count", lambda: 0)
    path = run_eval._save_baseline(
        _graded_report(), tmp_path, prefix="live-sem", arm="sem", dataset_file=dataset
    )
    assert json.loads(path.read_text())["cases"] == {
        "a": {"rank": 1, "hit": True},
        "b": {"rank": 3, "hit": True},
        "c": {"rank": None, "hit": False},
    }


# --- sabotage (#292 item 3): a degraded ranker must fail the gate's exit path ---


def _run_main(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("sys.argv", ["run_eval"])
    run_eval.main()


def test_clean_oracle_control_passes_the_gate(monkeypatch: pytest.MonkeyPatch) -> None:
    _run_main(monkeypatch)  # no SystemExit: floors held


def test_degraded_ranker_fails_the_floors(monkeypatch: pytest.MonkeyPatch) -> None:
    """Each entry gets the next question's pages: below both floors, and main() exits 1."""
    entries = load_golden_dataset(str(run_eval._resolve_dataset_path(None)))
    by_id = {e.id: entries[(i + 1) % len(entries)] for i, e in enumerate(entries)}

    def shifted(entry):  # noqa: ANN001, ANN202
        return [RetrievalResult(page_path=p, score=1.0) for p in by_id[entry.id].source_pages]

    monkeypatch.setattr(run_eval, "_oracle_retrieval", shifted)
    report = run_eval.run()
    assert report.hit_rate < run_eval.HIT_RATE_FLOOR
    assert report.mean_reciprocal_rank < run_eval.MRR_FLOOR
    with pytest.raises(SystemExit) as exc:
        _run_main(monkeypatch)
    assert exc.value.code == 1


def test_empty_retrieval_fails_the_floors(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(run_eval, "_oracle_retrieval", lambda entry: [])
    report = run_eval.run()
    assert report.hit_rate == 0.0
    with pytest.raises(SystemExit) as exc:
        _run_main(monkeypatch)
    assert exc.value.code == 1
