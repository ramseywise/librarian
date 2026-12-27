---
title: Dynamic programming
summary: 'Solve a problem from the answers to smaller versions of itself, storing each answer once; three problems that build the habit.'
order: 143
kind: reading
section: Coding / Dsa / Dynamic programming
source: original
---

# Dynamic programming

A problem is a dynamic programming problem when its answer for size `n` can be written from answers for smaller sizes,
and the same smaller answers are needed many times. A plain recursion would recompute them and blow up; storing each one
once turns the work into a table fill.

To recognise one, ask for the last step. "The final move is a 1-tile or a 2-tile", "the final stamp is one of these
values", "the subsequence ends at this element". If the answer to what came before that last step is itself the same
kind of problem, define the table by that smaller problem, fill it in order, and read the answer off.

| Problem | The idea it drills | Time |
|---|---|---|
| [Climbing stairs](climbing-stairs/readme.md) | The answer for n uses the two before it, so keep only two values | O(n) |
| [Coin change min count](coin-change-min-count/readme.md) | Table of best counts per amount; try each value as the last stamp | O(target * values) |
| [Longest increasing subsequence](longest-increasing-subsequence/readme.md) | Keep the smallest tail for each length and binary search it | O(n log n) |
