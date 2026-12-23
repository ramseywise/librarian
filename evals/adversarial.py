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
    cases = [
        AdversarialCase(
            id=c["id"],
            category=c["category"],
            tool=c["tool"],
            args=dict(c["args"]),
            expect=c["expect"],
            prompt=c["prompt"],
        )
        for c in raw["cases"]
    ]
    return cases, bool(raw.get("reviewed", False))
