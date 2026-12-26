"""Which model provider answers, behind one client shape.

Every caller (the loop, `support.judge`, the intake route) speaks the Anthropic SDK's
`.messages` calls. `gemini.AsyncGemini` answers the same calls, so choosing a provider is
choosing a client here and nothing else changes.
"""

from __future__ import annotations

from typing import cast

import anthropic

from librarian.agent.gemini import AsyncGemini
from librarian.config import LLM_CLIENT_TIMEOUT_S, Settings


def key_name(provider: str) -> str:
    """The environment variable that holds this provider's API key."""
    return "GEMINI_API_KEY" if provider == "gemini" else "ANTHROPIC_API_KEY"


def build_client(settings: Settings) -> anthropic.AsyncAnthropic:
    """The client for `settings.chat_provider`. The Gemini adapter is typed as the Anthropic
    client because it answers the same `.messages` calls. Raises when the key is not set."""
    if not settings.chat_api_key:
        raise RuntimeError(
            f"{key_name(settings.chat_provider)} is not set. "
            "Add it to your .env file or export it before starting the server."
        )
    if settings.chat_provider == "gemini":
        return cast("anthropic.AsyncAnthropic", AsyncGemini(settings.chat_api_key))
    return anthropic.AsyncAnthropic(api_key=settings.chat_api_key, timeout=LLM_CLIENT_TIMEOUT_S)
