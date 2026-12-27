"""Bounds on what one request re-sends: prior turns, and any one block of text.

Prior turns are text only (no tool blocks), so these cap what a follow-up costs; the oldest
turns go first. Trimmed in the agent layer and not at the API boundary so the eval harness and
any other caller get the same bounds.
"""

from __future__ import annotations

from collections.abc import Sequence

MAX_HISTORY_TURNS = 10
MAX_HISTORY_CHARS = 24_000


def trim_history(history: Sequence[dict[str, str]]) -> list[dict[str, str]]:
    """Bound prior turns by count, then by total characters, oldest first.

    A leading assistant turn left by the cut is dropped too, so the transcript the model
    sees still opens on a user turn.
    """
    turns = [{"role": t["role"], "content": t["content"]} for t in history][-MAX_HISTORY_TURNS:]
    while turns and sum(len(t["content"]) for t in turns) > MAX_HISTORY_CHARS:
        turns.pop(0)
    while turns and turns[0]["role"] != "user":
        turns.pop(0)
    return turns


def cap(text: str, limit: int) -> str:
    """`text` cut to `limit` characters (0 = no cap), with a note saying how much was left out."""
    if limit <= 0 or len(text) <= limit:
        return text
    return f"{text[:limit]}\n[... cut: {len(text) - limit} more characters not shown]"
