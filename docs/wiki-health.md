# Wiki health: telemetry, lint checks, health numbers

Moved from CLAUDE.md. Lint output order stays BLOCKER, then WARN, then NOTE.

## Telemetry (`data/telemetry/`)

Written by `librarian.wiki.telemetry`, never by hand. Outside `data/wiki/`, so the MCP index, relinker and graph don't see it.

- **Tracked:** `metrics.jsonl` (one row per day, at most 36, from `make wiki-snapshot`) and `operations.jsonl` (`log <op> "<detail>"`: last ~30 entries in full, older ones one row per month). This repo is public: `log` refuses text that names a private page.
- **Gitignored (query history):** `asked.jsonl` (`ask "<topic>"`) and `gaps.md` (`make wiki-gaps`).

## Lint checks

`uv run librarian wiki lint` runs these checks from a shell with no API key and no Claude Code (the `/lint` skill wraps it; `make lint` is the code linter, not this). It exits 1 while any BLOCKER is left. The output is long, so filter it: `uv run librarian wiki lint | grep BLOCKER`.

Run lint to find health issues. Check each of the following:

- **Orphan pages** — pages with no backlinks from any other wiki page
- **Missing frontmatter** — pages missing required frontmatter fields
- **Stale pages** — `updated` date older than 60 days (flag for review, don't auto-update; these flags feed `/compact-wiki` as retire/merge candidates)
- **Unresolved conflicts** — pages tagged `conflict` that haven't been resolved
- **Dead wikilinks** — `[[Page]]` references that don't correspond to an existing file
- **Missing summaries** — `summary:` field is empty or generic
- **Orphan raw files** — files in `data/raw/` with no corresponding wiki coverage
- **Dead sources** — a `sources:` entry that is not a URL and is not on disk (WARN); a page with a dead entry and no live one is **unsupported** (BLOCKER). Skipped where there is no `data/raw/` tree (a clone, CI, a host), and reduced to one NOTE where fewer than half of the local paths the pages name are on disk (a clone whose owner has added a first source of their own)
- **Untyped links** — `## See Also` entries without a `— type` annotation (>50% untyped = WARN)
- **Unrecognized link types** — typed-syntax annotations whose type is not canonical (WARN)
- **Ontology** — `librarian wiki check` WARNs (never the exit code) on `prerequisite-for` cycles (`ONT001`), `instance-of` declared both ways (`ONT002`) or with a `project` page as the general side (`ONT003`), and near-duplicate pages by title+summary token overlap (`ONT004`, threshold 0.35); public non-tombstone pages only
- **Bridge gaps** — domain pairs with >5 pages each but <3 cross-domain links (NOTE)
- **Stale suggestions** — `data/wiki/_relink_suggestions.md` entries older than 14 days unreviewed
- **Private leak** — a page outside `private/` has a wikilink resolving into `private/` (`make wiki-check`, exit 1; a 3+ word private title in public text is a WARN). A lesson outside `data/courses/private/` that links, embeds or lists a lesson id into it, or names a private wiki page (`[[...]]` or `wiki:`), also blocks, and so does a git-tracked file under either `private/` tree (pre-commit runs `wiki check --tracked-only`). Reports name the public file and line, never the private page

Output a prioritised list: BLOCKER (conflicts, dead links, private leak) → WARN (orphans, stale, untyped, missing or doubled topic in a `_topics.yaml` directory) → NOTE (missing coverage, bridge gaps, stale suggestions).

## When a source is deleted or changed after compile

Nothing recompiles a page on its own, so a page outlives its source unless someone acts. What happens, as proved by
`tests/core/test_stale_sources.py` (one source removed, one edited, in a temporary tree):

| Event | Manifest (`ingest pending`) | Pages citing it | What reports it |
|---|---|---|---|
| Source edited | listed as `changed` | unchanged, still served | `librarian ingest stale` (`changed`, with the public pages citing it) |
| Source deleted | not seen: the manifest only checks files that exist | unchanged, still served | `librarian ingest stale` (`deleted`, exit 1 while any page cites it); lint WARN `source not on disk` per entry |
| Source deleted, and it was the page's only one | as above | unchanged, still served | the same, plus lint BLOCKER `unsupported: no sources: entry is left on disk` |

The report names public pages and only counts private ones. It writes nothing to the wiki: re-source the page, rewrite
it, or retire it with `/compact-wiki`, then `librarian ingest stale --forget` drops the manifest entries of deleted
sources no page cites any more. A `changed` source is recompiled like any other (`/ingest <path>`).

A source taken back on purpose is `withdrawn`, not deleted: `librarian ingest withdraw` records it on the manifest
entry, `ingest stale` reports it while a live page cites it, and `librarian ingest trace <source>` lists every place
its pages are held. States, the artifact table and the procedure: [source-lifecycle.md](source-lifecycle.md).

Not closed: an unsupported page stays in the search index and in MCP answers until someone retires it. Lint is not run
in CI and the raw tree is not in git, so the check runs only on the owner's machine. No eval case covers it any more:
`ground-14` in `evals/golden_grounding.json` (a question answered only by a page with no source left on disk, where the
right behaviour is to cite nothing) was dropped on 2026-12-26 in the #215 review because it contradicted `chat-21`. It
had never been run with a model. No source in the real corpus has been deleted (0 on 2026-12-24; 48 changed).

## Health numbers (`make wiki-stats`)

Deterministic. Private pages, tombstones and underscore files are out of every rate; page count is printed but is not a health number. Between the bands reads `watch`. The bands are local heuristics, not research results. Average degree counts both ends of a link, so it reads double a links-per-page figure.

| Number | Definition | Healthy | Broken |
|---|---|---|---|
| Orphan rate | pages with no inbound wikilink ÷ pages | < 5% | > 15% |
| Average degree | (inbound + outbound links) ÷ pages | 8–20 | < 4 |
| Main component | pages in the largest connected component ÷ pages | ≥ 80% | < 60% |
| Stale rate | pages with `updated` older than 60 days ÷ pages | report only | none |
| Typed-link rate | typed See Also entries ÷ See Also entries | ≥ 50% | none |
| Stub rate | pages under 200 body words ÷ pages | < 5% | none |

`wiki stats` also prints **Unsupported paragraphs** when a `librarian wiki claim-support` run has left a report: paragraphs a judge model scored 0 against the best-matching sections of the page's own sources ÷ paragraphs judged, on a fixed sample of 30 public pages. It is not deterministic, has no band, and is not written to `metrics.jsonl`. The judge sees two matched sections, not the whole source, so read it as an upper bound.

---
