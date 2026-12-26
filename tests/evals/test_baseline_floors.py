"""The saved eval baseline records the floors the run was gated on (#257 item 2)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from evals import run_eval
from evals.graders import EvalReport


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
