---
title: 'Permutations: how to think about it'
summary: 'Fill positions one at a time from the unused items; the used-flags are what make every ordering appear exactly once.'
order: 142
kind: reading
section: Coding / Dsa / Backtracking / Permutations
source: original
---

# Permutations: how to think about it

## Start from the obvious

You could generate every `n`-tuple of items, with repeats allowed, and keep those with no repeats. That is `n^n` tuples
to find `n!` answers: for `n = 8`, 16.7 million tuples to find 40,320. Checking for repeats at the end wastes almost all
of it.

## The idea

Fill the result position by position. At each position, any item not yet used is a legal choice, and nothing else is.
Keep a `used` flag per item. Try an unused item, mark it, recurse for the next position, then unmark it and try the next
candidate. Two different paths differ at some first position, so they give different orderings, and every ordering is a
path, so each one is produced exactly once. The invariant is that `path` always holds distinct items and `used` marks
exactly those.

Looping over the items in input order at every level gives the order the contract asks for.

## Walk through

`orderings([1, 2, 3])`, first few steps:

| Path | Used | Action |
|---|---|---|
| `[]` | none | try 1 |
| `[1]` | 1 | try 2 (1 is used) |
| `[1, 2]` | 1, 2 | try 3 |
| `[1, 2, 3]` | all | record a copy, undo 3 |
| `[1, 2]` | 1, 2 | nothing left, undo 2 |
| `[1]` | 1 | try 3 |
| `[1, 3]` | 1, 3 | try 2, record `[1, 3, 2]` |

After the 1 branch is exhausted the loop at the top moves to 2.

## Cost

There are `n!` results of length `n`, so time is `O(n * n!)` and extra space is O(n) for the path, the flags and the
recursion, where `n` is the number of items. The result itself takes `n * n!` cells.

## Slips

- Appending `path` itself to the results. Later pops empty it, and every result ends up as the same empty list.
- Using `item in path` as the used check. It works but costs O(n) per test; a flag array makes it O(1).
- Forgetting to reset `used[i]` after the recursive call, so the later branches see too few choices.
- Sorting the input first. The contract wants input order, and sorting changes both the output and the caller's list.

## Go further

- If the list can hold duplicates, how do you stop the same ordering appearing twice?
- Can you produce the k-th ordering directly, without generating the first k - 1?
- What is the memory cost if you yield orderings one at a time instead of building the full list?
