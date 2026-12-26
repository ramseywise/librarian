"""Tell a provider failure from our own bug.

Categories follow the shared reliability contract (ramseywise/galactus#81): provider failures,
timeouts, rate limits and our own bugs are kept apart, and only some are worth retrying. The
loop records the category on the answer log and the span, so a rising `provider_error` count
reads as an outage and an `internal_error` as a defect in this repo.

Covers both clients the loop can hold: the Anthropic SDK and the Gemini adapter, which uses
`httpx`.
"""

from __future__ import annotations

from typing import Final

import anthropic
import httpx

TIMEOUT: Final = "timeout"
RATE_LIMIT: Final = "rate_limit"
PROVIDER_ERROR: Final = "provider_error"
INTERNAL_ERROR: Final = "internal_error"

# A retry can succeed for these; an internal bug fails the same way every time.
RETRYABLE: Final = frozenset({TIMEOUT, RATE_LIMIT, PROVIDER_ERROR})


def classify(exc: BaseException) -> str:
    """The category of `exc`. Anything that is not a recognised provider error is ours."""
    if isinstance(exc, anthropic.APITimeoutError | httpx.TimeoutException):
        return TIMEOUT
    if isinstance(exc, anthropic.RateLimitError):
        return RATE_LIMIT
    if isinstance(exc, anthropic.APIError):  # status errors, connection errors, bad streams
        return PROVIDER_ERROR
    if isinstance(exc, httpx.HTTPStatusError):
        return RATE_LIMIT if exc.response.status_code == 429 else PROVIDER_ERROR
    if isinstance(exc, httpx.TransportError):
        return PROVIDER_ERROR
    return INTERNAL_ERROR


def is_retryable(category: str) -> bool:
    return category in RETRYABLE
