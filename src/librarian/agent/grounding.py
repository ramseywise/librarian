"""What an answer may cite, and whether it did so honestly.

`Evidence` is the record of one run's tool calls: which pages a search showed, which were read
and what they said. A citation counts only if that page was read in this run; `report` turns
the answer text and the evidence into the `grounding` event.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from librarian.agent import support
from librarian.agent.tools import Tool, ToolResult
from librarian.retrieval import citations, corpus

# Inline citation form the system prompt asks for. Not [[...]]: wikilinks are
# title-keyed and appear inside the page bodies the agent quotes, so they would be
# indistinguishable from citations. "[page:" does not occur in the wiki.
CITATION_RE = re.compile(r"\[page:\s*([A-Za-z0-9][A-Za-z0-9_\-]*)\s*\]")

# A page id the model may name in read_page: a file stem, no glob characters or separators.
_PAGE_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_\-]*")

# A tool argument is kept in the telemetry line up to this length.
LOG_ARG_MAX_CHARS = 500

# How search results name a page.
_SEARCH_ID_RE = re.compile(r"\(id: `([^`]+)`\)")


def extract_citations(text: str) -> list[str]:
    """Page ids cited as [page:<id>], in first-seen order, deduplicated."""
    return list(dict.fromkeys(m.group(1) for m in CITATION_RE.finditer(text)))


def public_page_exists(page_id: str) -> bool:
    """True if a public wiki page has this stem.

    `page_id` can come from the model's own tool arguments, which page text can steer, so it is
    held to a plain stem (no glob characters or `/`) and a private page never counts: a highlight
    must not confirm that a private page exists.
    """
    if not _PAGE_ID_RE.fullmatch(page_id):
        return False
    return any(not corpus.is_private(f) for f in corpus.WIKI_DIR.rglob(f"{page_id}.md"))


@dataclass
class Evidence:
    """What one run's tool calls showed the model, in call order."""

    referenced: set[str] = field(default_factory=set)  # shown by a search, or read
    pages_read: list[str] = field(default_factory=list)
    page_texts: dict[str, str] = field(default_factory=dict)  # what read_page returned
    tool_calls: list[dict[str, str]] = field(default_factory=list)  # for the telemetry line

    def record(
        self, name: str, tool: Tool | None, args: Mapping[str, Any], result: ToolResult
    ) -> None:
        """Note one finished call. An error or a miss is logged as a call and shows nothing."""
        arg = str(args.get(tool.log_arg if tool else "page_id", ""))[:LOG_ARG_MAX_CHARS]
        self.tool_calls.append({"tool": name, "arg": arg})
        if result.is_error or result.miss:
            return
        if name == "search_wiki":
            self.referenced.update(m.group(1) for m in _SEARCH_ID_RE.finditer(result.content))
        elif name == "read_page":
            # The page the name resolved to, not the name: `chunk` can open `chunking`, and a
            # citation of `chunk` is then still a citation of a page that does not exist.
            page_id = result.ref or str(args.get("page_id", ""))
            self.referenced.add(page_id)
            if page_id not in self.pages_read:
                self.pages_read.append(page_id)
                self.page_texts[page_id] = result.content

    def highlight(self) -> list[str]:
        """The pages to light up in the graph: sourced from tool results only, so a cited id
        that no tool returned (a hallucinated citation) never lights a node."""
        return sorted(p for p in self.referenced if public_page_exists(p))


def report(
    answer: str, evidence: Evidence, min_overlap: float
) -> tuple[dict[str, Any], list[support.Pair]]:
    """The `grounding` event's fields for this answer, and the claim/page pairs behind them."""
    cited = extract_citations(answer)
    pairs = support.check(answer, evidence.page_texts, CITATION_RE, min_overlap)
    fields = {
        "cited": cited,
        "pages_read": evidence.pages_read,
        "ungrounded": [c for c in cited if c not in evidence.pages_read],
        # Each cited page's content hash now, so a later check can tell it has changed.
        "sources": citations.sources(cited),
        # Cited and read, but the claim beside the citation was not found in the page.
        **support.summary(pairs, judged=False),
    }
    return fields, pairs
