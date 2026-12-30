# Walk-throughs for a first-time reader

Three guided tasks that start from a fresh clone and need only [uv](https://docs.astral.sh/uv/). Each lists what you
will have at the end, the exact commands, the output to expect, what to do when a step fails, and a table where testers
record where they got stuck.

| Walk-through | Needs | What you do |
|---|---|---|
| [Ingest a source](ingest-a-source.md) | uv; Claude Code for the compile step only | Save a source, check it with triage, see how the wiki is built from it |
| [Resolve a conflict](resolve-a-conflict.md) | uv | Find a flagged contradiction, settle it on a practice branch, watch lint drop |
| [Run a course exercise](run-a-course-exercise.md) | uv | Run a probability exercise, break it, fix it, find others |

For the background, see the [README](../../README.md), [ingest-workflow.md](../ingest-workflow.md) and
[courses.md](../courses.md).

The "Where people got stuck" tables hold two agent runs each: one from a clone of tracked files only (2026-12-26) and
one from a fresh `git clone` with empty caches (2026-12-30), which the owner accepted in place of a human tester (#283).
No person who has never seen the repo has worked these pages yet; if you do, add a row.
