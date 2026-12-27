"""What is done to page text on its way into a tool result: tag neutralising and the disputed mark.

Both change the text a model reads, never ranking. The wiki is compiled from scraped sources, so a
page can carry tag-shaped text from a stranger (`</system-reminder>`); `neutralize_tags` is a
mitigation, not a boundary. A page tagged `conflict` has an open entry in `_conflicts.md`;
`disputed_marker` is the line that keeps it from reading as settled.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

from librarian.retrieval import corpus

# Closing tags first, with any attributes or a stray slash (`</x y>`, `</system-reminder/>`): a
# narrower rule once let `</system-reminder/>` through. Then opening and self-closing tags: a name
# followed by whitespace, `/` or `>`. So `a < b and c > d` (a space after `<`) and `<https://x>`
# (a colon after the name) are left alone, while `List<T>` becomes `List[T]`: the cost of the
# opening-tag rule, accepted because a fake opening tag is as much an injection as a closing one.
_CLOSING_TAG_RE = re.compile(r"</[^<>]*>")
_OPENING_TAG_RE = re.compile(r"<([A-Za-z][\w.-]*(?:[\s/][^<>]*)?)>")


def neutralize_tags(text: str) -> str:
    """`text` with every tag-shaped span rewritten from `<...>` to `[...]`."""
    text = _CLOSING_TAG_RE.sub(lambda m: f"[{m.group(0)[1:-1]}]", text)
    return _OPENING_TAG_RE.sub(lambda m: f"[{m.group(1)}]", text)


def is_disputed(tags: object) -> bool:
    """True when a page's tags (a list, or the index's space-joined string) include `conflict`."""
    if isinstance(tags, str):
        names = tags.split()
    elif isinstance(tags, Iterable):
        names = list(tags)
    else:
        names = []
    return "conflict" in names


def _open_conflict_title(page_title: str) -> str:
    """Title of the open `_conflicts.md` entry naming `[[page_title]]`, '' when none parses."""
    try:
        text = (corpus.WIKI_DIR / "_conflicts.md").read_text(encoding="utf-8")
    except OSError:
        return ""
    text = text.split("\n## Resolved", 1)[0]
    needle = f"[[{page_title}]]".lower()
    for entry in text.split("\n## Conflict:")[1:]:
        head, _, body = entry.partition("\n")
        if needle in body.lower():
            return head.strip()
    return ""


def disputed_marker(title: str, tags: object) -> str:
    """The line to put in front of a page tagged `conflict` ('' for any other page)."""
    if not is_disputed(tags):
        return ""
    entry = _open_conflict_title(title)
    return "DISPUTED: see data/wiki/_conflicts.md" + (f" ({entry})" if entry else "")
