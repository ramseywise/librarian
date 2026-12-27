"""The answer log (`logs/agent.jsonl`) and the token accounting that feeds it."""

from __future__ import annotations

import json
from datetime import UTC, datetime

from librarian.log_config import get_logger
from librarian.pricing import TokenUsage, cost_usd
from librarian.retrieval import corpus

log = get_logger(__name__)

AGENT_LOG_NAME = "agent.jsonl"


def log_answer(**fields: object) -> None:
    """Append one JSON line of answer telemetry to logs/agent.jsonl.

    Same contract as retrieval.corpus.log_retrieval: never raises — telemetry must not break a
    chat answer. The path is derived from corpus.LOGS_DIR at call time, so anything
    that redirects retrieval telemetry (the test autouse fixture) redirects this too.
    The answer text is deliberately not logged — only its shape.
    """
    try:
        corpus.LOGS_DIR.mkdir(exist_ok=True)
        entry = {"ts": datetime.now(UTC).isoformat(), **fields}
        with (corpus.LOGS_DIR / AGENT_LOG_NAME).open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
    except Exception as e:
        log.warning("agent.telemetry_failed", error=str(e))


def usage_tokens(response: object) -> TokenUsage:
    """Tokens a turn billed, split by rate: uncached input, output, cache read, cache write."""
    usage = getattr(response, "usage", None)
    if usage is None:
        return TokenUsage()

    def n(name: str) -> int:
        value = getattr(usage, name, 0)
        return value if isinstance(value, int) else 0

    return TokenUsage(
        input=n("input_tokens"),
        output=n("output_tokens"),
        cache_read=n("cache_read_input_tokens"),
        cache_write=n("cache_creation_input_tokens"),
    )


def cost(model: str, usage: TokenUsage) -> float | None:
    """Dollar cost of the answer's model calls; None for a model the price table lacks."""
    try:
        return round(cost_usd(model, usage), 6)
    except KeyError:
        return None


def jsonable(obj: object) -> object:
    """Fallback for json.dumps over SDK content blocks (pydantic models) in `messages`."""
    dump = getattr(obj, "model_dump", None)
    return dump() if callable(dump) else str(obj)
