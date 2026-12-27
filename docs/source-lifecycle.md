# Source lifecycle

What happens to a raw source after it is compiled, how to find everything derived from it, and how to take one back
(#234). The code is `src/librarian/ingest/lifecycle.py`, `manifest.py` and `stale.py`; the test is
`tests/core/test_source_lifecycle.py`.

## States

A source's state is read from its entry in the manifest (`data/raw/manifest.jsonl`) and from whether the file is on
disk. `uv run librarian ingest trace <source>` prints it.

| State | Meaning | How it gets there |
|---|---|---|
| `not compiled` | The file is on disk and has no manifest entry. | A new file under `data/raw/`. |
| `compiled` | The entry's hash matches the file. | `/ingest` marks it at close-out. |
| `changed` | The file's hash differs from the entry's. | The file was edited or re-fetched after compile. `/ingest <path>` recompiles it. |
| `deleted` | The entry exists and the file does not. | The file was removed by hand (the raw tree is append-only, so this is an accident or a clean-up). |
| `withdrawn` | The entry carries `withdrawn_at` and `withdrawn_reason`. The file stays on disk. | `uv run librarian ingest withdraw <source> --reason "..."`; `--undo` clears it. |
| `unknown` | No entry and no file. | A path nothing knows. `trace` exits 2. |

Two states the issue asked about are recorded nowhere: **reviewed** (a person has read the compiled page against the
source) and **superseded** (a newer source replaces this one). Neither has a field, a command or a check. Page-level
supersession exists (a tombstone points at its successor); source-level does not.

A withdrawn source is never recompiled: `ingest pending` skips it, the ingest check answers "withdrawn on <date>" even
if the file has changed, and a later `mark` keeps the withdrawal fields.

## Where a source reaches

A page's `sources:` frontmatter is the only durable link from a source to anything. Every other artifact is reached
through the page, by path or by title. No index, cache, release or lesson holds a raw path.

| Artifact | Linked to the source by | Traced | Dropped when |
|---|---|---|---|
| Wiki page | `sources:` on the page | yes, named (private pages are counted, never named) | A person retires or rewrites it. |
| Manifest entry `wiki_pages` | recorded at compile | yes, as `recorded-only` when the page no longer cites the source | Never rewritten; see Findings. |
| Search index rows (`pages`, `sections`) | page path | yes, per index file: the built index, the local index, each release index | The next index build: a tombstone or a missing page gets no row. |
| Embeddings cache | page path | yes | The next embedding run prunes paths that are no longer embedded. |
| Content release (`wiki/` tree) | page path | yes, the release being served | The next `librarian release build` and pull. |
| `data/wiki/_index.md` | page title | yes | A person removes the line. |
| Public lessons | `wiki:` frontmatter or `[[Title]]` | yes, lesson path | A person removes the link. The lesson loader already ignores a link to a tombstone. |
| Reading extraction (`scripts/papers/extractions/<key>.json`) | the source's `key` frontmatter | yes | Not dropped by anything. |
| Query cache | index build id | no | A new build is served, or the process restarts. |
| `logs/agent.jsonl`, `logs/retrieval.jsonl` | page name | no | `librarian ops prune-logs`, by age. |
| Earlier releases kept on a host for rollback | page path | no (but refused at pin and pull, see right) | `release pin` and `release pull` refuse a release whose public pages cite a source in the `withdrawn` list of the newest other release on disk (or the served one), unless `--allow-withdrawn`. Each release manifest carries that list from build time; one built before the field existed has none. A host with no newer release on disk has nothing to check against and allows it. A release already served is not re-checked. `librarian release list` shows them; pruned after two newer ones. |
| Git history of `data/wiki/` and of published release archives | page path | no | Not dropped. |

`trace` prints the four untraced rows with every run, so the gap is not read as coverage.

## Commands

```bash
uv run librarian ingest trace <source>            # everything derived from it; reads only
uv run librarian ingest trace <source> --check    # exit 1 while anything still serves it
uv run librarian ingest withdraw <source> --reason "author asked"
uv run librarian ingest withdraw <source> --undo
uv run librarian ingest withdraw <source> --plan  # per citing page: retire or rebuild; writes nothing
uv run librarian ingest withdraw <source> --cleared <page> ...  # after the reviewer passes a rebuild
uv run librarian ingest stale                     # deleted, withdrawn and changed sources, with citing pages
```

`--check` prints one `SERVED` line per place: a live page that cites the source, a store that still holds a citing
page, a store that could not be opened (not proved is not clear), a lesson that links one, and a count of live
private pages. `ingest stale` exits 1 while a deleted or withdrawn source is still cited by a live page.

`withdraw` writes only the manifest entry. It does not touch a page, an index or a lesson. It records `rebuild_pending` there: the public pages that cite the source next to another one (the marker lives in the manifest, so no public page changes). `ingest stale` prints each as `REBUILD-PENDING` and exits 1, and `trace --check` prints a `SERVED` line, until `--cleared <page>` removes it. `--cleared` refuses a page that still lists the source in `sources:`. It cannot see the reviewer's verdict, so running it after a PASS is a step of the procedure below. `--undo` drops the marker; a re-mark keeps it.

## Withdrawing a source

1. `uv run librarian ingest withdraw <source> --reason "..."`.
2. `uv run librarian ingest trace <source>` and work through the pages it lists:
   - A page whose only source this is: retire it as a tombstone (same filename, `tombstone` in tags, one-line body;
     template in [wiki-templates.md](wiki-templates.md)).
   - A page with other sources (`withdraw --plan` and `withdraw` print it as `rebuild`): dispatch `ingest-worker` in
     rebuild mode with the page and the withdrawn source. It rewrites the page from the remaining sources only, without
     reading the old body, and removes this source from `sources:`. Then `ingest-reviewer` in rebuild mode checks that
     every claim of the new body is supported by a source still listed, and uses the old body (`git show HEAD:<page>`)
     only to name claims that vanished and should not have. On PASS, run
     `uv run librarian wiki verify --against HEAD <page>` (sentences lost with a reason are passed with `--reason`),
     then `uv run librarian ingest withdraw <source> --cleared <page>`. Until then `ingest stale` and `trace --check`
     exit 1. A rewrite is a reviewed agent pass, not a recompile: the reviewer's PASS is a judgement the code cannot
     re-run.
   - Private pages are counted only. Find them with a local search for the source path under `data/wiki/private/`.
3. Remove the lesson links and the `_index.md` lines the trace lists.
4. Rebuild: `make index-rebuild` locally, and a new content release for a host.
5. `uv run librarian ingest trace <source> --check` and `uv run librarian ingest stale` until both exit 0.

Steps 2 to 4 are done by an operator (with agents for the rebuilds). `withdraw` does not do them, and until they are done the source is still served.

## Decision: a withdrawn source is hidden

Decided by the owner on 2026-12-25. A page that rests on a withdrawn source alone is retired as a tombstone. The index
build, the embedder and the lesson loader already skip tombstones, so no retrieval code changes; the tombstone itself
stays readable through `read_page` and carries only its one line. A page with other sources keeps them and loses the
claims that rested on the withdrawn one, by the rebuild in step 2.

This makes withdrawal the second thing, after `/compact-wiki`, that creates a tombstone. Such a tombstone has no
successor, so its body is `Retired YYYY-MM-DD. Source withdrawn.` and not a `supersedes` link.

Not chosen: **marked** (the page stays served with a notice, so search and MCP still return the content) and **claim
removed** as the only action (a page does not record which claim came from which source, so nothing can check it).

## Findings from the inventory

- The manifest's `wiki_pages` is not a reliable source-to-page record. It is written once at compile and not updated
  when a page moves or stops citing the source. On 2026-12-25 the traced real source (below) had its page recorded at
  a path that no longer exists. Re-marking a changed source no longer loses the older compile: the replaced entry
  (hash, date, run id, pages) is appended to a `prior` list on the new one, shown as `prior` rows in `ingest trace`. The newest 10 are kept (`PRIOR_KEEP`).
  Expand-only: readers that do not know the key ignore it. Entries marked before this change have no `prior`.
- `sources:` is parsed separately in six places (lint, `ingest stale`, ingest close-out and `ingest trace` among
  them). Nothing keeps them in agreement.
- The readings ledger and the manifest are not connected: a paper's ledger row does not know its raw file's state.
- Withdrawal is by exact path. A source saved twice under two names is two sources.

## What was checked

- `tests/core/test_source_lifecycle.py` builds a temporary tree (a raw source, a sole-source page, a two-source page,
  a private page, a lesson, an index built by the real indexer, an embeddings table in the cache's schema, a release
  tree), withdraws the source, runs steps 2 to 4 and asserts that no `pages` or `sections` row, embedding row,
  release file or lesson link holds its content, and that `--check` exits 0. Passed locally on 2026-12-25; not yet
  run in CI. The embeddings table is hand-written, since tests load no model.
- One read-only run on a real source, 2026-12-25, laptop: `ingest trace data/raw/agent-skills/adk-cheatsheet/SKILL.md`
  found one live public page with 10 other sources, held in the built index, the local index, the embeddings cache
  and `_index.md`, no lesson link, and one stale `recorded-only` path. `--check` exited 1, as it should for a
  compiled source.
- The rebuild marker (`rebuild_pending`, `--plan`, `--cleared`) is tested in `test_source_lifecycle.py` on a temporary tree: a withdrawn source with a shared page keeps `ingest stale` and `trace --check` at exit 1 until the page is cleared. Not run on the real wiki.
- No real source has been withdrawn. The procedure has not been run on the real wiki or on a host.
