# Handover (2026-12-23)

## What this session did

Ramsey asked for the refactor plan in an external "Staff AI Engineer audit" of Librarian to be executed, then for the rest of
it on a branch for a clean PR. Everything is on `refactor/audit-2026-12`, **staged, not committed, not pushed**.

Checks on the final tree, dev Mac, 2026-12-23: `pytest tests/ --ignore=tests/e2e` 6016 passed, 11 skipped; `make lint`,
`make lint-imports`, `make typecheck`, `make skills-check` clean; `make wiki-check` 0 blockers; `make eval-gate` all six arms
passed with the same numbers as before the ranking split; frontend `vitest` 1155 passed (84 files), `tsc`, `eslint` and
`npm run build` clean. Nothing was run on a host, against Postgres, in a browser, or against a real model.

### Done (rows in `docs/status.md`, all level `built`)

- Execution safety: container lab runner; per-user limits on course search, lab runs, slide builds, citation checks, voice
  session start; 16 MiB body ceiling; route-table access walk; two-user isolation tests; code-map API auth; retrieval-log
  retention; table of every log stream and its bound (`docs/operations.md`).
- Agent runtime: `agent/loop.py` split; typed `ToolResult` (`miss`, `ref`); registry is the one validator on every surface
  (`agent/mcp_adapter.py`); adversarial tool-use tests; cross-surface MCP contract tests.
- Retrieval: `ranking.py` over `candidates`/`blend`/`section_signal`/`expansion`; `PageRead`/`lookup_page`;
  `librarian index info`; index lifecycle metrics; commit-aware code map.
- Frontend: `WikiGraph`, `Atlas`, `useChatStream`, `App`, `useWikiData` decomposed; a11y and layout tests; Atlas has a
  "Browse as a list" control again.
- Knowledge engineering: `wiki/schema.py` (frontmatter model used by lint); manifest `run_id`, `ingest fields|provenance`;
  `wiki relink-eval`; skill and agent definition tests.
- Docs: `docs/adr/` (5 records), security review reconciled, status, operations, code-layout, CONTRIBUTING.
- Dependencies: docutils 0.23.2, transformers 5.27.1, `npm audit fix`.

### Behaviour changes to know about

- A `<page>#<heading>` read with no such section, and a citation of an id that only loosely matched, no longer count as
  grounded.
- Unknown argument keys are ignored on stdio and hosted MCP (they used to be refused); bad arguments read the same everywhere.
- New 429s, a 413 over 16 MiB, 422 on course search `q` over 200 characters, 400 (was 500) on non-JSON voice bodies.
- `codemap` skips an unchanged clean repo (`--force` re-walks). Run `make codemap-reindex` once so `list_repos` shows commits.
- Lint reports 76 more WARNs on the real wiki (73 type-tag, 3 dead `sources:`); none fixed.

## Unfinished / needs Ramsey

- The index was staged wholesale by someone other than this session near the end: it includes `scripts/papers/*.jsonl`
  and the Choco `.docx` in `docs/`, which this session did not write. Check before committing.
- This file is tracked by git although CLAUDE.md calls it git-ignored.
- Human review of the golden sets and of `evals/golden_adversarial.json` (machine-written, flagged as unreviewed).
- Paid evals (`eval-chat`, `eval-grounding`), Postgres and migration qualification, restore drill, any host check.
- Browser click-through: graph, Atlas (list pill, keyboard), chat, narrow layout drawer and chat focus, remembered sidebar.
- Decisions: retrieval-log retention default (0); local runner still passes provider keys to online labs; MCP tool budget
  (14 against SANYI's 12); limits on study-write POSTs; retention for `audit` and `login_tokens`; compose log rotation;
  `model:` for three agents (`audience-editor`, `curriculum-steward`, `drill-reviewer`); pillow CVE-2026-137940 (no fix
  listed); a vulnerability-scan step in CI.

## Where the next session starts

After Ramsey commits and opens the PR: watch the first CI run (the new tests have only run locally), then work the decisions
above. Do not move any status row past `built` on the strength of this session.
