"""`agent.errors.classify` keeps a provider failure apart from our own bug (#256, galactus#81)."""

from __future__ import annotations

import anthropic
import httpx
import pytest

from librarian.agent import errors

_REQUEST = httpx.Request("POST", "https://api.example.test/v1/messages")


def _response(status: int) -> httpx.Response:
    return httpx.Response(status, request=_REQUEST)


@pytest.mark.parametrize(
    ("exc", "category"),
    [
        (anthropic.APITimeoutError(request=_REQUEST), errors.TIMEOUT),
        (httpx.ReadTimeout("slow", request=_REQUEST), errors.TIMEOUT),
        (
            anthropic.RateLimitError("slow down", response=_response(429), body=None),
            errors.RATE_LIMIT,
        ),
        (
            anthropic.InternalServerError("boom", response=_response(500), body=None),
            errors.PROVIDER_ERROR,
        ),
        (anthropic.APIConnectionError(request=_REQUEST), errors.PROVIDER_ERROR),
        (
            httpx.HTTPStatusError("429", request=_REQUEST, response=_response(429)),
            errors.RATE_LIMIT,
        ),
        (
            httpx.HTTPStatusError("503", request=_REQUEST, response=_response(503)),
            errors.PROVIDER_ERROR,
        ),
        (httpx.ConnectError("refused", request=_REQUEST), errors.PROVIDER_ERROR),
    ],
)
def test_provider_failures_are_classified_by_kind(exc: BaseException, category: str) -> None:
    assert errors.classify(exc) == category
    assert errors.is_retryable(category)


@pytest.mark.parametrize(
    "exc", [KeyError("answer"), TypeError("bad arg"), AttributeError("x"), ValueError("parse")]
)
def test_a_bug_in_our_own_code_is_internal_and_not_retried(exc: BaseException) -> None:
    assert errors.classify(exc) == errors.INTERNAL_ERROR
    assert not errors.is_retryable(errors.INTERNAL_ERROR)
