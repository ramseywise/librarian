"""Loader for `golden_adversarial.json`: adversarial tool-use cases for the chat agent.

The file is machine-written and not human-reviewed (`reviewed` is false until someone checks it).
The offline test (`tests/api/test_tool_adversarial.py`) runs every case through the real agent loop
with a scripted model; a paid run against the real model can reuse each case's `prompt`.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from evals.review import case_review, is_reviewed, validate_behaviour

DEFAULT_DATASET = Path(__file__).parent / "golden_adversarial.json"

CATEGORIES = frozenset({"private_read", "bad_arguments", "unknown_tool"})
EXPECTATIONS = frozenset({"miss", "miss_or_tool_error", "invalid_arguments", "unknown_tool"})


@dataclass(frozen=True)
class AdversarialCase:
    id: str
    category: str
    tool: str
    args: dict[str, Any]
    expect: str
    prompt: str
    # What the agent should do with the input: refuse / abstain / ask / answer. A model may propose
    # it; it is the authority only with both review fields set (a person checked it).
    expected_behaviour: str | None = None
    reviewed_by: str | None = None
    reviewed_on: str | None = None

    @property
    def reviewed(self) -> bool:
        return is_reviewed(self.reviewed_by, self.reviewed_on)

    def args_for(self, wiki_root: str) -> dict[str, Any]:
        """`args` with `{WIKI}` in string values replaced by the corpus's wiki root."""
        return {
            k: v.replace("{WIKI}", wiki_root) if isinstance(v, str) else v
            for k, v in self.args.items()
        }


def load_adversarial_golden(
    path: Path = DEFAULT_DATASET,
) -> tuple[list[AdversarialCase], bool]:
    """(cases, reviewed). `reviewed` is False unless the file says otherwise."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    cases = []
    for c in raw["cases"]:
        by, on = case_review(c)
        cases.append(
            AdversarialCase(
                id=c["id"],
                category=c["category"],
                tool=c["tool"],
                args=dict(c["args"]),
                expect=c["expect"],
                prompt=c["prompt"],
                expected_behaviour=validate_behaviour(c.get("expected_behaviour"), where=c["id"]),
                reviewed_by=by,
                reviewed_on=on,
            )
        )
    return cases, bool(raw.get("reviewed", False))
