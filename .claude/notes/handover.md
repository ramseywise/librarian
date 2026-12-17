# Handover

> One live file. Overwrite it at the end of every session; read it at the start of the next.
> Working state, not documentation. This file is tracked by git: keep private names out of it.

## Done (2026-12-17), staged, not committed

- MCP server connects in about a second: it answers the handshake first and refreshes the index behind it.
  Before, the refresh (about 50 s) ran first and clients gave up at 30 s.
- An index refresh no longer aborts when a page was touched but its text didn't change (read-only connection).
- `LIBRARIAN_CALLER` names the calling repo in `logs/retrieval.jsonl`. README has the `.mcp.json` snippet.
- galactus `.mcp.json` points at `librarian mcp` (it named a deleted file). Unstaged there; its index holds other work.
- New worked example: `system-design-round/examples/order-taking-agent.md`, reviewed by drill-reviewer.
- 65 broken handbook links fixed; `make crosswalk-check` reports 0 problems.
- New note and lab: data-science/05 `04b-matching-order-lines-to-a-catalogue`. New section "Slow movers: when most
  weeks are zero" in data-analytics/06 note 10. Both reviewed, findings logged.
- New note and lab: ai-engineering/08 `04b-phone-lines-and-product-vocabulary`. New section on writes that move money
  in ai-engineering/03 note 03b. Both reviewed, findings logged; both linked from the two design-round examples.
- Docs no longer say to author in learn-ai-engineering.
- Checks: pytest 5443 passed, 59 skipped; ruff, pyright and lint-imports pass.

## Public release work (2026-12-17, second session), staged, not committed

- Plan: `.claude/docs/plans/2026-12-17-public-release.md` (git-ignored). The repo stays public: do not propose making it private.
- Hosted MCP at `/mcp` (five knowledge tools; `LIBRARIAN_MCP_ACCESS` off/key/public, default key). Code tools on
  `/api/tools` are admin-only now. Course warmup 68 s to 4.5 s. A first search waits for the index instead of failing.
- README rewritten; `.env.example` complete; personal connector entries removed from `.claude/settings.json`.
- Postgres job added to `ci.yml`: passes locally, has not run in CI yet.
- Uncleared third-party material is listed in `data/courses/THIRD_PARTY.md`; `tests/core/test_third_party.py` stops it growing.
- 166 cache, log and lock files untracked; `*.pdf` ignored.
- Licences added: MIT (`LICENSE`) for code, CC BY 4.0 (`LICENSE-CONTENT`) for wiki and courses.
- Shrink done: 71 unused images removed; reports, syllabus, diagrams, graph screenshot and one lab data file untracked. 62.8 MB
  tracked, from 95 MB. `scripts/papers/blurbs` is still tracked: 392 of 2,432 have no automatic refill.
- Checks: pytest 5486 passed, 63 skipped; container e2e 15 passed locally with a ready index (a cold build took 11 min on 4 CPUs); ruff, pyright, lint-imports pass.
- The six unlicensed course groups are rewritten in our own words: `interviewing/rounds/`, `drills/coding/algorithms`
  (89), `implementation` (4), `ml-coding` (6), `problems/property-search` and `drills/python/advanced`. All 99 coding
  solutions pass their own tests. 8-word overlap with the old upstream text is under 0.1% in each drill group.
- `property-search` now has real code to debug (`src/search.py`). It has no answer key in the repo, on purpose. Other
  problems there, feed-ranker for one, still describe a `src/` that was never added.
- `drills/coding/dsa/` (194 files) is rewritten too, reviewed by four drill-reviewers, all solutions pass. 0.5% overlap with
  the old text. Its upstream `LICENSE` stays as credit for the layout and choice of problems.
- PR 204 (vite) failed `e2e-container` because the runner embedded the whole corpus inside the API start-up and passed the
  1200 s limit; vite is not the cause. Now `librarian index build --incremental` runs first in its own container, the
  script waits for both workers' course warm-up (66 s locally) before testing, and CI
  caches `var/e2e-index`. The first run on main is a cold build. After it is green, rebase the PR.
- `evals/golden_courses.json` `programming-107` points at the new handbook pages. `make manifest-check` passes now.
- Next: Ramsey commits and CI goes green, then the in-place history clean-up (plan phase 3; the GitHub repo is not
  deleted), then one host. The rewrite must be committed before the clean-up.

## Next

1. Ramsey: commit both repos, then start a new session in each so the librarian server reconnects.
2. Look in `logs/retrieval.jsonl` for rows with `"caller": "galactus"` after the next galactus session.
3. Plan for the rest: `.claude/docs/plans/2026-12-17-librarian-galactus-symbiosis.md` (git-ignored).
4. Tiers: no note in ai-engineering/08 has one. `/curriculum tier` is the way to set them; 04b was left without one too.
5. `/slides` runs for data-science/05 (note 04b), data-analytics/06 (note 10), ai-engineering/08 (note 04b) and
   ai-engineering/03 (note 03b, quoting section).
6. e2e tests reported failing locally on 2026-11-29 (`test_reading_and_theme.py`, `test_screenshot.py`, parts of
   `test_ui_smoke.py`), with two axe violations: color-contrast on `.wiki-node-domain`,
   label-content-name-mismatch on `.deck-card-open`. Recheck: the 2026-12-17 run had no failures but 59 skips.
7. Done: partial builds in `var/index/` deleted, and each build now clears leftovers.

## Gotchas

- An empty `data/courses/private/` in a checkout without the mirror arms `test_images_resolve_inside_the_module` (46 false failures). Delete the empty dir.
- Running the API locally without a key: `LIBRARIAN_CHAT_ENABLED=false`.
- Rerunning `ch10_operations_supply_chain.py` writes PNGs to a stray `data/courses/data-analytics/sources/images/`
  (stale path in `practice/chartstyle.py`). Copy what you need to the module's `assets/`, then delete the stray folder.
