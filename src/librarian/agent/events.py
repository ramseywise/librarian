"""The events `run_agent_stream` yields, in the shape the API sends as SSE.

Order: token* → grounding → highlight? → done. The frontend validates the same shapes
(`app/src/hooks/chat/types.ts`), so a field added here is added there.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

# Notices the loop appends to the answer text when it ends some other way than a final turn.
REFUSED = "\n\n[The model declined to answer this request.]"
MAX_TURNS_REACHED = "\n\n[Stopped after the maximum number of tool turns.]"
TIMED_OUT = "\n\n[The request timed out. Please try again.]"
FAILED = "\n\n[An error occurred. Please try again.]"


def token(content: str) -> dict[str, Any]:
    return {"type": "token", "content": content}


def grounding(fields: Mapping[str, Any]) -> dict[str, Any]:
    return {"type": "grounding", **fields}


def highlight(pages: Sequence[str]) -> dict[str, Any]:
    return {"type": "highlight", "pages": list(pages)}


def done(answer_id: str) -> dict[str, Any]:
    return {"type": "done", "answer_id": answer_id}
