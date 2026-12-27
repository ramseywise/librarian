---
title: 'Permutation in a string: how to think about it'
summary: 'A rearrangement is just the same character counts, so slide a window of the pattern length and update the counts by one.'
order: 197
kind: reading
section: Coding / Dsa / Recursion / Permutations in string
source: original
---

# Permutation in a string: how to think about it

## Start from the obvious

Generate every arrangement of the pattern recursively (fix the first character, arrange the rest), and test whether each
one appears in the text. For a pattern of length m that is up to m! strings, and each `in` check costs O(len(text)).
Ten distinct characters already means 3.6 million arrangements. The recursion is a useful reference for tiny inputs and
a
dead end for real ones.

## The idea

A string is a rearrangement of the pattern exactly when it has the same count of every character. Order carries no
information. So the question becomes: is there a window of length `len(pattern)` in the text whose character counts
equal the pattern's?

Windows of one fixed length are connected: moving the window one step right adds one character and removes one. Keep
`need`, a dictionary of how many of each character the window is still missing (the pattern counts at the start), and
`missing`, the number of characters in total still missing. Adding a character that is needed lowers `missing`; removing
one that was counted raises it. When `missing` is 0 the window is a rearrangement. Each step is O(1), so you never
recount the window.

## Walk through

Pattern `aab`, text `cabaz`, window length 3. `need` starts as a:2, b:1 and `missing` as 3.

| window | change | need (a, b) | missing | match |
|---|---|---|---|---|
| `cab` | add c (not needed, need c: -1), add a, add b | a:1, b:0 | 1 | no |
| `aba` | remove c, add a | a:0, b:0 | 0 | yes |

After the first window `missing` is 1 because one a is still absent. Sliding to `aba` removes the `c` (its counter goes
back from -1 to 0, no effect on `missing`) and adds the second a, so `missing` reaches 0 and the function returns
`True` without looking at `baz`.

## Cost

With n the length of the text and m the length of the pattern: O(n + m) time, since the counts are built in O(m) and the
window moves n - m times at O(1). Space is O(k) for k distinct characters. The recursive brute force is O(m! * n).

## Slips

- Checking only that the window contains the pattern's characters, not that the counts match. `ab` is not a
  rearrangement
  of `aab`.
- Recounting each window from scratch, which is O(n * m).
- Letting a counter for an unneeded character make `missing` negative. Only change `missing` when a needed character
  crosses zero in the right direction.
- Off-by-one on the window: it should have exactly `len(pattern)` characters after each removal.

## Go further

- How would you return the start index of every matching window?
- What changes if the pattern may contain wildcard characters that match anything?
