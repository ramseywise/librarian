# Handover

> One live file. Overwrite it at the end of every session; read it at the start of the next.
> Git-ignored (`.claude/notes/`) — it is working state, not documentation.

## Done (2026-11-29, branch main), staged, not committed

CI on main has been red since 2026-11-19 and every dependabot PR inherits it. Fixes staged:

- `tests/api/test_courses.py`: autouse fixture resets `courses._current` (stale catalog cache leaked between tests; flaked in CI only).
- `data/courses/data-science/02-deep-learning/_flashcards.md`: regenerated (`make flashcards`).
- `app/src/components/TagFilterPanel.tsx`: `wikiTopics` no longer exported (eslint react-refresh warning).
- `src/librarian/api/umap_layout.py`: `from umap.umap_ import UMAP` (umap 0.6 has py.typed, no re-export); `tests/api/test_umap_layout.py` patches `umap.umap_` too.
- `uv.lock` torch 2.15.0, `docker/requirements-torch-cpu.txt` `torch==2.15.0+cpu` with new hashes (PR 191 needs this).
- `tests/e2e/test_ui_smoke.py`: `test_graph_tab` opens "Browse & filter" first; concept jump waits 60 s for Close (CI layout is slow). These two are all `run_container.sh` runs.

Checks: pytest 5099 pass (non-e2e), ruff/pyright/import contracts clean, eslint+tsc clean, vitest 684 pass, the two container e2e tests pass 3/3 against `make app`.

## Next

1. Ramsey commits + pushes main, then `@dependabot rebase` on 191, 188, 185, 184, 182, 181, 180, 179, 178, 177. PR 188's last e2e failure was an index build >1200 s on a slow runner (2026-11-20), likely transient.
2. PR 190 (`chore/cartographer-telemetry-ingest-worker`): merge main in, then fix `test_courses_tab_and_concept_jump` (title "Graph · Librarian" mismatch with the select-only Atlas) and `test_graph_tab`.
3. Atlas card cleanup: DONE and staged on 190's branch in worktree `/private/tmp/claude-501/-Users-ramsey-wise-workspace-librarian/b3341491-b74d-47da-845e-e774f1d66b97/scratchpad/pr190` (tsc clean, vitest 965 pass). Ramsey commits it there (or `git worktree remove` after). Merging main in afterwards also clears the one eslint warning.
4. 14 more e2e tests fail locally on main but are not in CI (`test_reading_and_theme.py`, `test_screenshot.py`, rest of `test_ui_smoke.py`): stale selectors ("Ask the wiki agent" → "Ask the librarian", filters behind "Browse & filter", `.map-count`), plus two real axe violations: color-contrast on `.wiki-node-domain`, label-content-name-mismatch on `.deck-card-open`.

## Not mine

`.gitignore` (partly), `app/tsconfig.tsbuildinfo`.
