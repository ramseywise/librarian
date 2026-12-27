"""Retrieval over the compiled wiki and the course lessons: one index, one ranking, one API.

Callers (the MCP server, the chat agent, the eval harness) use only the names exported here.

    search(query, domain, limit, expand)  rendered results, as the `search_wiki` tool returns
    search_rows(...)                      ranked rows plus the degradation reasons they ran under
    best_sections(query, paths, table)    each ranked page's section that best fits the query
    best_section_block(ref, section)      that section rendered for a model (capped, with its ref)
    degraded_notice(reasons)              the warning line to put in front of a model
    read_page(path_or_title)              one page or lesson, private pages excluded
    present(lookup)                       a lookup as a model is shown it: tags neutralised, disputed marked
    list_domain(domain), list_pages(...)  listings; domain_briefing(domain) concatenates a domain
    index_is_built()                      an index is ready to read (probe; builds nothing)
    embeddings_unavailable()              the rerank cannot run: no extra, or the model failed
    open_index()                          a connection to the index: a read-only cursor on the
                                          installed IndexHandle, else a refreshed read-write one
    IndexHandle, set_handle, get_handle   the process's read-only handle on a built index
    rebuild_index()                       from-scratch build of an index artifact
    embeddings_ready()                    the model is loaded, or the rerank is off (readiness probe)
    disabled("fts", "embeddings")         switch BM25 / the semantic rerank off, for the evals

Modules: `corpus` (locations, privacy, telemetry), `index` (build, refresh, open), `artifact` (the
index as a built file, `librarian index build`), `handle` (the read-only handle), `ranking`
(BM25 + semantic blend, typed-edge expansion), `format` (rendering), `pages` (read and list),
`graph_expansion` (one-hop typed neighbours), `embeddings` (the model, vectors and caches).
"""

from librarian.retrieval.artifact import rebuild_index
from librarian.retrieval.embeddings import embeddings_ready, embeddings_unavailable
from librarian.retrieval.format import SECTION_RESULTS, best_section_block, degraded_notice
from librarian.retrieval.format import search_text as search
from librarian.retrieval.handle import IndexHandle, IndexNotReadyError
from librarian.retrieval.index import (
    IndexBusyError,
    get_handle,
    index_is_built,
    open_index,
    set_handle,
)
from librarian.retrieval.page_text import disputed_marker, neutralize_tags
from librarian.retrieval.pages import (
    MCP_BRIEFING_MAX_CHARS,
    PageRead,
    domain_briefing,
    list_domain,
    list_pages,
    lookup_page,
    present,
    read_page,
)
from librarian.retrieval.ranking import best_sections, disabled, prime_cache, search_rows

__all__ = [
    "MCP_BRIEFING_MAX_CHARS",
    "SECTION_RESULTS",
    "IndexBusyError",
    "IndexHandle",
    "IndexNotReadyError",
    "PageRead",
    "best_section_block",
    "best_sections",
    "degraded_notice",
    "disabled",
    "disputed_marker",
    "domain_briefing",
    "embeddings_ready",
    "embeddings_unavailable",
    "get_handle",
    "index_is_built",
    "list_domain",
    "list_pages",
    "lookup_page",
    "neutralize_tags",
    "open_index",
    "present",
    "prime_cache",
    "read_page",
    "rebuild_index",
    "search",
    "search_rows",
    "set_handle",
]
