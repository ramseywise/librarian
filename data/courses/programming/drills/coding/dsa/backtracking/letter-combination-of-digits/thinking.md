---
title: 'Letter combination of digits: how to think about it'
summary: 'Why one recursion level per digit enumerates every combination once, and why the depth is the digit count, not the letter count.'
order: 140
kind: reading
section: Coding / Dsa / Backtracking / Letter combination of digits
source: original
---

# Letter combination of digits: how to think about it

## Start from the obvious

For two digits you would write two nested loops. For three, three loops. The brute force is correct but the number of
loops is fixed in the source code, so it breaks the moment the digit string has a length you did not plan for. The cost
of the answer itself cannot be avoided: with `n` digits and up to `k` letters each there are up to `k^n` combinations,
and any solution has to write them all.

## The idea

Replace the fixed nesting with recursion. Level `i` of the recursion owns digit `i`. It loops over that digit's letters,
appends one to the path, recurses to level `i + 1`, then removes it. When the level equals the number of digits, the
path is a complete word, so record it. Each complete path is one choice of letter per digit, and the loops cover every
choice exactly once, so nothing is missed or repeated.

Because level 0 loops outermost, the first digit changes slowest, which is the order the problem asks for.

## Walk through

`expand("23", {"2": "ab", "3": "cd"})`:

| Level | Path before | Letters tried | Result |
|---|---|---|---|
| 0 | `` | `a` | go down |
| 1 | `a` | `c`, `d` | record `ac`, `ad` |
| 0 | `` | `b` | go down |
| 1 | `b` | `c`, `d` | record `bc`, `bd` |

## Cost

Time is `O(k^n * n)`: up to `k^n` words, each joined from `n` letters. `n` is the number of digits and `k` the largest
number of letters on one key. Extra space is O(n) for the path and the recursion, not counting the result.

## Slips

- Returning `[""]` for empty input. The contract says `[]`, and without the early return the recursion would produce one
  empty word.
- Saving the path list itself, not `"".join(path)`. The list is emptied by the later pops.
- Looping over the digit characters at each level instead of the letters of the key at that level.
- Skipping the pop after recursing, which leaves letters from a finished branch in the next word.

## Go further

- What changes if some keys may also be skipped, so a digit can contribute no letter?
- Rewrite it without recursion. What data structure replaces the call stack, and does the order stay the same?
- Given a word list, how would you stop a branch as soon as no word starts with the current prefix?
