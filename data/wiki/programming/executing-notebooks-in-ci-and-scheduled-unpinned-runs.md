---
title: Executing Notebooks in CI and Scheduled Unpinned Runs
tags: [programming, pattern]
summary: Execute every chapter notebook on each push and on a monthly cron against unpinned dev requirements, fail on code cells with a null execution count, and let the scheduled run catch library breaks; the cost is that a red scheduled run nobody watches stays red.
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-4.md
---

# Executing Notebooks in CI and Scheduled Unpinned Runs

`AllenDowney/ThinkStats` (`20a7729bbd7d`): the Makefile target `tests` runs `pytest --nbmake` over `soln/chap*.ipynb` plus `scripts/check_outputs.py`, which fails on a code cell with a null `execution_count`; `.github/workflows/tests.yml` runs it on 3 operating systems, Python 3.12 and 3.13, with a monthly cron. `PROJECT_BOARD.md` Task 1 records that pandas 3 changed `stack()` and broke chapter 12 in CI while a local environment on 2.3.3 stayed green, and that CI was red for seven scheduled runs unwatched (the repo's own account). Statistical content rests on the book alone (self-reported).

Lessons: the scheduled unpinned run moves discovery earlier but needs an owner, such as a self-closing failure issue. Labs that download data need a skip list. A convert-and-execute step for markdown-paired notebooks can write nowhere in the course tree.

## See Also
- [[Python Packaging and Tooling]] — related
- [[Eval Suite Maintenance]] — related
