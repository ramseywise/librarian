"""scripts/check_number_claims.py: a number repeated across surfaces agrees everywhere."""

from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location(
    "check_number_claims", ROOT / "scripts" / "check_number_claims.py"
)
assert _spec and _spec.loader
cnc = importlib.util.module_from_spec(_spec)
sys.modules["check_number_claims"] = cnc  # dataclasses look the module up here
_spec.loader.exec_module(cnc)

REAL_SURFACES = [
    "CLAUDE.md",
    "docs/code-layout.md",
    "docs/status.md",
    "docs/adr/0004-ranking-is-steps-over-modules.md",
    "evals/run_eval.py",
    "docs/number-claims.json",
]


def _copy_repo(tmp_path: Path) -> Path:
    for rel in REAL_SURFACES:
        dest = tmp_path / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / rel, dest)
    return tmp_path


def test_current_repo_passes(capsys: pytest.CaptureFixture[str]) -> None:
    assert cnc.main(["--root", str(ROOT)]) == 0
    assert "number-claims OK" in capsys.readouterr().out


def test_edited_surface_fails_naming_both_files(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = _copy_repo(tmp_path)
    layout = root / "docs/code-layout.md"
    layout.write_text(
        layout.read_text().replace("all six `make eval-gate`", "all five `make eval-gate`")
    )
    assert cnc.main(["--root", str(root)]) == 1
    out = capsys.readouterr().out
    assert "eval_gate_arm_count" in out
    assert "declared 'six' in CLAUDE.md" in out
    assert "docs/code-layout.md says 'five'" in out


def test_dated_history_row_is_not_flagged(tmp_path: Path) -> None:
    # status.md gives course MRR 0.818 on 2026-12-23 and 0.825 on 2026-12-25: both are right.
    root = _copy_repo(tmp_path)
    text = (root / "docs/status.md").read_text()
    assert "`course` 0.964 / 0.818" in text and "course 0.964/0.825" in text
    assert cnc.check(root, cnc.load_claims(root / "docs/number-claims.json")) == []


def test_editing_the_dated_value_is_flagged(tmp_path: Path) -> None:
    root = _copy_repo(tmp_path)
    status = root / "docs/status.md"
    status.write_text(
        status.read_text().replace("`course` 0.964 / 0.818", "`course` 0.964 / 0.999")
    )
    errors = cnc.check(root, cnc.load_claims(root / "docs/number-claims.json"))
    assert len(errors) == 1
    assert "ranking_split_course_2026-12-23" in errors[0]
    # The 2026-12-25 claim on the same arm is untouched.
    assert "rerank_none_course" not in errors[0]


def test_surface_without_a_mention_is_stale(tmp_path: Path) -> None:
    root = _copy_repo(tmp_path)
    (root / "evals/run_eval.py").write_text("# nothing here\n")
    errors = cnc.check(root, cnc.load_claims(root / "docs/number-claims.json"))
    assert errors
    assert any("evals/run_eval.py has no mention" in e for e in errors)


def test_claim_without_setup_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "claims.json"
    path.write_text(
        json.dumps({"claims": [{"id": "x", "value": "1", "context": "(1)", "surfaces": ["a.md"]}]})
    )
    with pytest.raises(cnc.ClaimsError, match="setup"):
        cnc.load_claims(path)
