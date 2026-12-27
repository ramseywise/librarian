"""librarian.sanitize: invisible characters out of text that is quoted, printed or read by a model."""

from __future__ import annotations

import pytest

from librarian.sanitize import code_span, escape_invisible, sanitize_text, strip_invisible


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


def test_sanitize_turns_every_line_separator_into_a_space() -> None:
    # Each of these is a control that must read as a gap, not be dropped (mutation pass 2026-12-27).
    for sep in "\n\r\t\v\f\x1c\x1d\x1e\x1f\x85":
        assert sanitize_text(f"a{sep}b") == "a b"
    # Ordinary letters next to them are left alone ("X" was once swallowed by a mutant).
    assert sanitize_text("aXb") == "aXb"


def test_code_span_caps_at_its_own_limit() -> None:
    assert code_span("x" * 300) == "`" + "x" * 200 + "`"
    assert code_span("x" * 300, 5) == "`xxxxx`"


def test_strip_invisible_keeps_tabs_and_spacing_but_drops_hidden_characters() -> None:
    assert strip_invisible("\tif x:\u200b  return\u202e 1") == "\tif x:  return 1"
    assert strip_invisible("a\x00b\x1bc\x7fd\U000e0041e") == "abcde"
    assert strip_invisible("") == ""
    assert strip_invisible("plain, ünïcode") == "plain, ünïcode"
    # A newline is a control: unlike `sanitize_text` it is dropped, not turned into a space.
    assert strip_invisible("a\nb") == "ab"
