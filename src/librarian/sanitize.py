"""Make text from outside safe to print, quote or hand to a model.

A leaf module, like `librarian.pricing`: it imports nothing from librarian, so every layer may use
it. The characters it removes are Unicode categories Cc (controls: NUL, ESC, DEL, C1) and Cf
(format: zero-width space and joiner, the bidirectional overrides U+202A-U+202E and isolates
U+2066-U+2069, the tag block U+E0000-U+E007F, soft hyphen). None is visible, all can change how a
line reads or what an agent reading it is told. Newlines and tabs are controls too, but are
collapsed to a space rather than dropped, so words stay apart.
"""

from __future__ import annotations

import unicodedata

_INVISIBLE = frozenset({"Cc", "Cf"})


def _is_invisible(ch: str) -> bool:
    return unicodedata.category(ch) in _INVISIBLE


def sanitize_text(text: str, limit: int = 200) -> str:
    """One line: Cc and Cf characters dropped, whitespace collapsed, capped at `limit` characters."""
    spaced = "".join(" " if ch in "\n\r\t\v\f\x1c\x1d\x1e\x1f\x85" else ch for ch in text)
    kept = "".join(ch for ch in spaced if not _is_invisible(ch))
    return " ".join(kept.split())[:limit]


def strip_invisible(line: str) -> str:
    """One line of a multi-line text (a patch, a file) with its Cc and Cf characters dropped,
    tabs and spacing kept, so indentation and code read as they were."""
    return "".join(ch for ch in line if ch == "\t" or not _is_invisible(ch))


def code_span(text: str, limit: int = 200) -> str:
    """`text` sanitised and wrapped in a Markdown code span; backticks inside become apostrophes."""
    return f"`{sanitize_text(text, limit).replace('`', chr(39))}`"


def escape_invisible(text: str) -> str:
    """`text` with each Cc and Cf character shown as a visible escape (`\\u202e`, `\\U000e0041`)
    instead of dropped, for reports where the reader should see that something was there."""
    out: list[str] = []
    for ch in text:
        if not _is_invisible(ch):
            out.append(ch)
        elif ord(ch) <= 0xFFFF:
            out.append(f"\\u{ord(ch):04x}")
        else:
            out.append(f"\\U{ord(ch):08x}")
    return "".join(out)
