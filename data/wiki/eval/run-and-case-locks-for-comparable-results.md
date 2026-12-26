---
title: Run and Case Locks for Comparable Results
tags: [eval, harness-and-ci, pattern]
summary: "Hash each eval case and the run's settings, store the hashes on every result row, and refuse to resume, compare or publish rows whose case, settings or source tree changed."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-5.md
---

# Run and Case Locks for Comparable Results

Edit a case or change a flag after a partial run and the old rows are still counted. Two peer harnesses lock this.

## Case and suite hashes (VulcanBench)

`morganlinton/VulcanBench` at `8c9f31310ecc`:

- `harness/suite_lock.py` writes `suite.lock.json` with a `task_hash` per task (starting repo, issue prompt, hidden tests, tests spec, verifier, gold patch; cosmetic metadata excluded) and a `lock_digest` (sha256 over version plus sorted task hashes, independent of file formatting) recorded in every run summary.
- `make check-suites` fails CI when a frozen task changes; an external suite with no matching lock is refused; the leaderboard flags runs whose hash no longer matches (the CI claim is self-reported; the code was read).
- Source tree: each `summary.json` has a `source` block (commit, describe, dirty, dirty_paths). `harness/cli.py:373` `_guard_source_tree` refuses a suite run with uncommitted changes to the harness, tasks, sandbox, config or lockfile; `--allow-dirty` marks the run unpublishable.

## Resume refused on changed settings (Roller)

`Valen-Team/Roller` at `c6f0b9d83550`:

- `src/roller/run_lock.py:97-140` `build_run_lock` records model, harness, timeout, user-simulator settings, task-bundle digests, execution settings and model config, credentials stripped.
- `:151-198` `_differences` returns at most 8 readable differences; `--resume` exits when `lock.json` differs.
- `:21` `LEGACY_MIGRATION_FILENAME`: a run with no lock is marked untrusted rather than guessed at. `REVIEW.md:11-13` requires any new sample-affecting flag to enter the lock.

## Combined rule

Case hash in the row and in the resume key; settings object (model id, prompt digest, retrieval config, price-table date) in the run header; dirty tree means untrusted.

## See Also
- [[frozen-version-stamps-on-logged-results]] — related
- [[lost-case-regression-comparison]] — related
- [[eval-suite-maintenance]] — related
