---
title: 'Generate parenthesis: how to think about it'
summary: 'Why two counters are enough to build only valid bracket strings, and what that saves over filtering all 2^(2n) strings.'
order: 138
kind: reading
section: Coding / Dsa / Backtracking / Generate parenthesis
source: original
---

# Generate parenthesis: how to think about it

## Start from the obvious

Write every string of `2n` characters from `(` and `)`, then keep the balanced ones. There are `2^(2n)` strings and each
needs an O(n) check. For `n = 12` that is about 16 million strings to find 208,012 answers. Most of the work builds
strings that were doomed after a few characters.

## The idea

Build the string left to right and keep two counters: how many `(` are placed and how many `)`. A string is balanced
exactly when no prefix has more `)` than `(` and the totals match. So at each step the rules are local. You may add `(`
while fewer than `n` are placed. You may add `)` only while `closed < opened`. Every prefix produced this way can be
finished into a valid string (just close what is open), so no branch is ever wasted, and every valid string is produced
exactly once because each valid string is one path through those choices.

Trying `(` before `)` gives lexicographic order for free, since `(` sorts first.

## Walk through

For `n = 2`, each row is a call, shown as the prefix with (opened, closed):

| Prefix | opened, closed | Next move |
|---|---|---|
| `` | 0, 0 | only `(` |
| `(` | 1, 0 | `(` or `)` |
| `((` | 2, 0 | `(` is full, so `)` |
| `(()` | 2, 1 | `)` |
| `(())` | 2, 2 | done, record |
| `()` | 1, 1 | `(` only, since `closed == opened` |
| `()(` | 2, 1 | `)` |
| `()()` | 2, 2 | done, record |

## Cost

Time is proportional to the output size: about `n` characters copied for each of the Catalan-many answers, so `O(n *
C(n))`, where `n` is the number of pairs. Extra space is O(n) for the recursion and the path, not counting the result.

## Slips

- Adding `)` when `closed <= opened` instead of `closed < opened`. That allows a close with nothing open.
- Checking `opened < n` for `(` but forgetting that `)` is limited by `opened`, not by `n`.
- Appending the shared path list to the results instead of a joined string, so every result ends up empty after the
  undo.
- Forgetting `path.pop()` after the recursive call, so later branches inherit stale characters.

## Go further

- How many strings does the code visit for `n = 3`, counting partial prefixes? Does that match your estimate?
- Change it to allow two kinds of bracket, `()` and `[]`. What state do you need now?
- Can you rank the k-th valid string without listing the earlier ones?
