"""evals.compare: lost ids are listed, and runs that are not comparable exit 2 (#292 item 1)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from evals import compare


def _baseline(cases: dict[str, bool], **over: object) -> dict:
    data = {
        "arm": "sem",
        "golden_set_hash": "h1",
        "embedding_model_id": "m1",
        "n_entries": len(cases),
        "cases": {k: {"rank": 1 if v else None, "hit": v} for k, v in cases.items()},
    }
    return data | over


def _write(tmp_path: Path, name: str, data: dict) -> Path:
    p = tmp_path / name
    p.write_text(json.dumps(data))
    return p


def test_one_flipped_case_is_listed_as_lost(tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    base = _write(tmp_path, "b.json", _baseline({"a": True, "b": True, "c": False, "d": False}))
    cand = _write(tmp_path, "c.json", _baseline({"a": True, "b": False, "c": True, "d": False}))
    code = compare.main(["--baseline", str(base), "--candidate", str(cand)])
    out = capsys.readouterr().out
    assert code == 0
    assert "lost: b" in out
    assert "gained: c" in out
    assert "shared misses: d" in out


@pytest.mark.parametrize(
    "override",
    [{"golden_set_hash": "h2"}, {"embedding_model_id": "m2"}, {"n_entries": 99}],
)
def test_mismatched_provenance_exits_2(tmp_path: Path, override: dict) -> None:
    base = _write(tmp_path, "b.json", _baseline({"a": True}))
    cand = _write(tmp_path, "c.json", _baseline({"a": True}, **override))
    assert compare.main(["--baseline", str(base), "--candidate", str(cand)]) == 2


def test_baseline_without_cases_is_not_comparable(tmp_path: Path) -> None:
    old = _baseline({"a": True})
    del old["cases"]
    base = _write(tmp_path, "b.json", old)
    cand = _write(tmp_path, "c.json", _baseline({"a": True}))
    assert compare.main(["--baseline", str(base), "--candidate", str(cand)]) == 2
