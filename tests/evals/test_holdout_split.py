"""The holdout split is reported on its own line and never moves a gated number (#304)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from evals import run_eval
from evals.graders import SPLITS, load_golden_dataset

EVALS = Path(__file__).resolve().parents[2] / "evals"


def _entry(eid: str, page: str, split: str | None = None) -> dict:
    item = {
        "id": eid,
        "category": "rag",
        "query": f"question {eid}",
        "expected_answer": "an answer",
        "source_pages": [page],
        "difficulty": "easy",
    }
    if split is not None:
        item["split"] = split
    return item


def _write(tmp_path: Path, items: list[dict]) -> str:
    path = tmp_path / "golden.json"
    path.write_text(json.dumps(items))
    return str(path)


def test_split_defaults_to_dev_and_rejects_unknown(tmp_path: Path) -> None:
    path = _write(tmp_path, [_entry("a", "data/wiki/rag/a.md")])
    assert load_golden_dataset(path)[0].split == "dev"
    bad = _write(tmp_path, [_entry("a", "data/wiki/rag/a.md", split="test")])
    with pytest.raises(ValueError, match="split 'test'"):
        load_golden_dataset(bad)


def test_missed_holdout_entries_do_not_move_the_gated_numbers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    items = [_entry(f"d{i}", f"data/wiki/rag/d{i}.md") for i in range(4)]
    items += [_entry(f"h{i}", f"data/wiki/rag/h{i}.md", split="holdout") for i in range(2)]
    path = _write(tmp_path, items)
    oracle = run_eval._oracle_retrieval

    # Every holdout entry misses; every dev entry hits.
    monkeypatch.setattr(
        run_eval, "_oracle_retrieval", lambda e: [] if e.split == "holdout" else oracle(e)
    )
    report = run_eval.run(dataset_path=path)

    assert report.n_entries == 4
    assert report.hit_rate == 1.0 and report.mean_reciprocal_rank == 1.0
    assert (report.n_holdout, report.holdout_hit_rate, report.holdout_mrr) == (2, 0.0, 0.0)
    assert {r.entry_id for r in report.retrieval_results} == {"d0", "d1", "d2", "d3"}
    assert "holdout n=2" in str(report)


def test_no_holdout_line_without_holdout_entries(tmp_path: Path) -> None:
    report = run_eval.run(dataset_path=_write(tmp_path, [_entry("a", "data/wiki/rag/a.md")]))
    assert report.holdout_hit_rate is None
    assert "holdout" not in str(report).lower()


def test_baseline_keeps_holdout_out_of_cases(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    items = [_entry("d0", "data/wiki/rag/d0.md"), _entry("h0", "data/wiki/rag/h0.md", "holdout")]
    path = Path(_write(tmp_path, items))
    report = run_eval.run(dataset_path=str(path))
    data = run_eval._baseline_data(
        report, "ts", prefix="baseline", arm=None, dataset_file=path, floors=None
    )
    assert set(data["cases"]) == {"d0"}
    assert data["holdout"] == {"n": 1, "hit_rate": 1.0, "mrr": 1.0}
    assert data["n_entries"] == 1


def test_committed_holdout_sets_are_the_size_the_issue_asks_for() -> None:
    for name in ("golden_dataset.json", "golden_multihop.json"):
        entries = load_golden_dataset(str(EVALS / name))
        assert all(e.split in SPLITS for e in entries)
        holdout = [e for e in entries if e.split == "holdout"]
        assert len(holdout) == 20, f"{name}: {len(holdout)} holdout entries"
        assert not any(e.negative for e in holdout)
