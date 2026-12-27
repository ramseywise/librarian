"""The six gated arms are named in four places; they must agree (#292 item 2).

An empty arm already exits 1 (measured: `--dataset <[]>` prints FLOOR VIOLATIONS), so no
per-arm entry-count file is needed. Compared against the gate set, not the `--arm` choices,
which also include the ungated `lex`.
"""

from __future__ import annotations

import re
from pathlib import Path

from evals import run_eval

ROOT = Path(__file__).resolve().parents[2]
GATE_ARMS = {"sem", "nofts", "uniform", "course", "graph", "multihop"}


def _makefile_arms() -> set[str]:
    text = (ROOT / "Makefile").read_text()
    body = re.search(r"^eval-gate:\n((?:\t.*\n)+)", text, re.M)
    assert body, "eval-gate target not found in Makefile"
    return set(re.findall(r"--arm (\w+)", body.group(1)))


def _workflow_arms() -> set[str]:
    text = (ROOT / ".github/workflows/eval-gate.yml").read_text()
    m = re.search(r"^\s*arm:\s*\[([^\]]*)\]", text, re.M)
    assert m, "arm matrix not found in eval-gate.yml"
    return {a.strip() for a in m.group(1).split(",") if a.strip()}


def _claude_md_arms() -> set[str]:
    text = (ROOT / "CLAUDE.md").read_text()
    m = re.search(r"all six `make eval-gate` arms \(([^)]*)\)", text)
    assert m, "eval-gate arm list not found in CLAUDE.md"
    return set(re.findall(r"`(\w+)`", m.group(1)))


def test_makefile_runs_the_gate_arms() -> None:
    assert _makefile_arms() == GATE_ARMS


def test_workflow_matrix_runs_the_gate_arms() -> None:
    assert _workflow_arms() == GATE_ARMS


def test_live_arm_floors_cover_the_gate_arms() -> None:
    assert set(run_eval.LIVE_ARM_FLOORS) == GATE_ARMS


def test_claude_md_names_the_gate_arms() -> None:
    assert _claude_md_arms() == GATE_ARMS
