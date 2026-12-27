"""No query is written twice across the golden sets that share the entry schema (#292).

Excluded: versions, grounding, adversarial, chat and codemap have their own schemas.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

EVALS = Path(__file__).resolve().parents[2] / "evals"
EXCLUDED = {
    "golden_versions.json",
    "golden_grounding.json",
    "golden_adversarial.json",
    "golden_chat.json",
    "golden_codemap.json",
}

# Known duplicates, kept as written (entries are never deleted by the screen): {normalised query}.
KNOWN_DUPLICATES: set[str] = set()


def _norm(query: str) -> str:
    return re.sub(r"\W+", " ", query.lower()).strip()


def test_no_duplicate_query_across_golden_files() -> None:
    seen: dict[str, list[str]] = defaultdict(list)
    files = [f for f in sorted(EVALS.glob("golden_*.json")) if f.name not in EXCLUDED]
    assert len(files) >= 4
    for f in files:
        for item in json.loads(f.read_text()):
            seen[_norm(item["query"])].append(f"{f.name}:{item['id']}")
    dupes = {q: ids for q, ids in seen.items() if len(ids) > 1 and q not in KNOWN_DUPLICATES}
    assert not dupes, f"duplicate golden queries: {dupes}"
