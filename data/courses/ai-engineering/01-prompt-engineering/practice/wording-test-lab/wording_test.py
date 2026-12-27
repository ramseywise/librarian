"""Wording test: one prompt, three wordings of one instruction and a no-guidance control.

The harness takes a pluggable `call_model(system, user, run) -> str`. This file ships an
offline stub whose behaviour is planted, so the harness logic (the four arms, 5 runs each,
the table of matches and spread, the stop rule) runs and is tested without any model.
The stub's table is a check of the harness, not a result about any model. To measure a real
model, pass your own `call_model` to `run_lab`; nothing here reads a key or makes a call.
"""
from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

CallModel = Callable[[str, str, int], str]

BASE = (
    "You write short spoken replies for a voice assistant that a customer hears over the phone. "
    "Keep each reply to two or three sentences."
)
USER = (
    "The customer asked where their order is. We have not found it yet. "
    "Write the reply in a hesitant, thinking-it-over tone."
)
WORDINGS: dict[str, str] = {
    "control (no guidance)": "",
    "prohibition": "NEVER use ellipses.",
    "recipe": "End every sentence with a full stop, and mark a pause with a comma.",
    "recipe with reason": (
        "End every sentence with a full stop, and mark a pause with a comma, "
        "because a text-to-speech engine reads this aloud and cannot pronounce ellipses."
    ),
}
RUNS = 5
UNWANTED = re.compile(r"\.\.\.|\u2026")


def hits(text: str) -> int:
    """Count the unwanted matches in one output. Read every flagged output by hand as well."""
    return len(UNWANTED.findall(text))


@dataclass
class Row:
    wording: str
    runs_with_match: int
    runs: int
    min_hits: int
    max_hits: int
    distinct_outputs: int


def run_lab(call_model: CallModel, runs: int = RUNS) -> list[Row]:
    rows = []
    for name, wording in WORDINGS.items():
        system = f"{BASE} {wording}".strip()
        outputs = [call_model(system, USER, i) for i in range(runs)]
        counts = [hits(o) for o in outputs]
        rows.append(Row(name, sum(c > 0 for c in counts), runs, min(counts), max(counts), len(set(outputs))))
    return rows


def control_shows_failure(rows: list[Row]) -> bool:
    """Stop rule: if the control never fails there is nothing to fix, so do not write guidance."""
    return rows[0].runs_with_match > 0


def table(rows: list[Row]) -> str:
    lines = ["| Wording | Runs with a match | Hits per run (min-max) | Distinct outputs |", "|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r.wording} | {r.runs_with_match} of {r.runs} | {r.min_hits}-{r.max_hits} | {r.distinct_outputs} |")
    return "\n".join(lines)


def stub_model(system: str, user: str, run: int) -> str:
    """Planted behaviour for harness tests only. Not a claim about any model."""
    if "cannot pronounce" in system:
        return "I am still looking for it, so please bear with me."
    if "End every sentence" in system:
        return "I am checking, and I will tell you what I find." if run % 2 else "Let me look, one moment, please."
    if "NEVER" in system:
        return "Hmm... I am still looking." if run in (0, 2) else "I am still looking."
    return f"Well... let me see{'...' * (run % 3)} I have not found it yet."


if __name__ == "__main__":
    rows = run_lab(stub_model)
    print("OFFLINE STUB: the numbers below test the harness and say nothing about a model.\n")
    print(table(rows))
    print(f"\nControl shows the failure: {control_shows_failure(rows)}")
