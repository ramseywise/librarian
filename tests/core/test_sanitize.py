"""librarian.sanitize: invisible characters out of text that is quoted, printed or read by a model."""

from __future__ import annotations

import pytest

from librarian.sanitize import code_span, escape_invisible, sanitize_text


@pytest.mark.parametrize(
    "hidden", ["\u200b", "\u202e", "\u2066", "\U000e0041", "\x00", "\x1b", "\u00ad", "\x7f"]
)
def test_sanitize_drops_cc_and_cf(hidden: str) -> None:
    assert sanitize_text(f"a{hidden}b") == "ab"


def test_sanitize_collapses_whitespace_and_caps() -> None:
    assert sanitize_text("a \n\t b\r\nc") == "a b c"
    assert sanitize_text("x" * 500, 200) == "x" * 200
    assert len(sanitize_text("x" * 500)) == 200


def test_code_span_neutralises_backticks() -> None:
    assert code_span("a `b` \u202ec") == "`a 'b' c`"


def test_escape_invisible_shows_what_was_there() -> None:
    assert escape_invisible("a\u202eb") == "a\\u202eb"
    assert escape_invisible("a\U000e0041b") == "a\\U000e0041b"
    assert escape_invisible("plain text, ünïcode ok") == "plain text, ünïcode ok"
