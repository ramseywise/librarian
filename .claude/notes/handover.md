# Handover

> One live file. Overwrite it at the end of every session; read it at the start of the next.
> Working state, not documentation. NOTE: `.claude/notes/` is NOT in `.gitignore`, so this file
> was committed in 746f0769. Decide whether to `git rm --cached` it and ignore the dir.

## Done (2026-11-29)

- main CI green on 746f0769 (first green since 2026-11-19): course-catalog cache reset, flashcards regen, eslint `wikiTopics`, umap import, torch 2.15.0 lock, two container e2e tests.
- PR 190 (`chore/cartographer-telemetry-ingest-worker`), worktree
  `/private/tmp/claude-501/-Users-ramsey-wise-workspace-librarian/b3341491-b74d-47da-845e-e774f1d66b97/scratchpad/pr190`:
  `git merge --no-commit origin/main` staged, plus `tests/e2e/test_ui_smoke.py` concept jump now goes
  lesson chip → concept page ("<title> · Librarian") → "Show in graph" → "Graph · Librarian" → Close visible.
  Checks on merged tree: eslint 0 warnings, tsc clean, ruff clean, pytest 4852 pass (non-e2e), both container e2e tests pass.
- Atlas card cleanup (Read wiki note ↗ link first, Links, Learn, tags, small Sources last) is in
  `git stash` "atlas card cleanup" (stash@{0}) for 190's branch; vitest passed before stashing.

## Next

1. Ramsey, in the 190 worktree: commit the merge; `git stash pop`; `git add` AtlasPageDetail.tsx, atlas.css, Atlas.test.tsx; commit; push. Watch 190's CI.
2. `@dependabot rebase` on 191, 188, 185, 184, 182, 181, 180, 179, 178, 177; verify they go green. 188's last e2e failure was a >1200 s index build (likely transient).
3. 14 e2e tests fail locally but are not in CI (`test_reading_and_theme.py`, `test_screenshot.py`, rest of `test_ui_smoke.py`): stale selectors, plus two real axe violations: color-contrast on `.wiki-node-domain`, label-content-name-mismatch on `.deck-card-open`.
4. After 190 merges: `git worktree remove` the pr190 worktree.

## Gotchas

- An empty `data/courses/private/` in a checkout without the mirror arms `test_images_resolve_inside_the_module` (46 false failures). Delete the empty dir.
- Running 190's API locally without a key: `LIBRARIAN_CHAT_ENABLED=false`.

## Not mine

`.gitignore` (partly), `app/tsconfig.tsbuildinfo`.
