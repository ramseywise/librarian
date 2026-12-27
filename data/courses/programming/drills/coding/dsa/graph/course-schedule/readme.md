---
title: Course schedule
summary: 'Decide whether jobs with must-finish-before rules can be put in a valid order, which fails exactly when the rules contain a cycle.'
order: 153
kind: reading
section: Coding / Dsa / Graph / Course schedule
source: original
---

# Course schedule

## Problem

A build system has `job_count` jobs numbered `0` to `job_count - 1` and a list of rules. A rule `(before, after)` means
job `before` must finish before job `after` may start. Write `can_order(job_count, rules)` that returns `True` if the
jobs can be run one after another so that every rule is respected, and `False` otherwise.

- A job with no rules can run at any time. A repeated rule is harmless.
- A rule `(j, j)` makes the order impossible.
- `job_count = 0` returns `True`. Every number in a rule is in range. Expect O(jobs + rules) time.

## Example

`can_order(4, [(0, 1), (1, 2), (0, 3)])` is `True`: run 0, then 1, 3 and 2 in any order that keeps 1 before 2.
`can_order(3, [(0, 1), (1, 2), (2, 0)])` is `False`: each job waits for another in the loop, so none can go first.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode Course Schedule](https://leetcode.com/problems/course-schedule/).
