---
title: 'Longest substring without repeating: how to think about it'
summary: 'Learn the sliding window with a last-seen table, where the left edge jumps past a repeated character instead of creeping.'
order: 113
kind: reading
section: Coding / Dsa / Arrays and strings / Longest substring without repeating
source: original
---

# Longest substring without repeating: how to think about it

## Start from the obvious

Try every start position, extend to the right until a character repeats, and record the length. With a set to detect
repeats that is O(n^2) in the worst case (a string with no repeats re-reads almost everything from each start). The
waste is visible: once you know `s[i..j]` is clean and `s[j+1]` clashes, starting again at `i + 1` re-checks
characters you have already vetted.

## The idea

Keep a window `[left, right]` that is always clean, and move `right` one step at a time. When `s[right]` was last seen
at index `p` and `p >= left`, the window now contains a repeat, and the only way to fix it is to move `left` past
`p`. Any smaller `left` still contains both copies, and any larger one throws away more than needed. So set
`left = p + 1`. After that, the window is clean again, and its length `right - left + 1` is a candidate answer.

Storing the last index of every character makes the jump a single assignment instead of a loop that removes
characters one at a time. The check `p >= left` matters: a character last seen before the window started is not in
the window, so it must not drag `left` backwards. The invariant is that `left` never decreases, and that every
character inside the window has its last index inside the window.

## Walk through

`s = "rotorcraft"` (indices 0 to 9):

| right | char | last seen | left after | window | length |
|-------|------|-----------|------------|--------|--------|
| 0 | r | none | 0 | r | 1 |
| 1 | o | none | 0 | ro | 2 |
| 2 | t | none | 0 | rot | 3 |
| 3 | o | 1 | 2 | to | 2 |
| 4 | r | 0 (before window) | 2 | tor | 3 |
| 5 | c | none | 2 | torc | 4 |
| 6 | r | 4 | 5 | cr | 2 |
| 7 | a | none | 5 | cra | 3 |
| 8 | f | none | 5 | craf | 4 |
| 9 | t | 2 (before window) | 5 | craft | 5 |

The best length is 5. Rows 4 and 9 are the ones the `p >= left` check protects.

## Cost

Time is O(n) for a string of n characters, since `right` visits each position once and each step is a dictionary
lookup. Space is O(k), where k is the number of distinct characters.

## Slips

- Writing `left = last[ch] + 1` without the `last[ch] >= left` guard. On `abba` the final `a` pulls `left` back from 2
  to 1 and reports 3.
- Computing the length as `right - left` and being off by one.
- Updating `last[ch]` before reading it.
- Returning the longest clean substring itself when only its length is asked for, which needs extra bookkeeping.

## Go further

- How would you return the substring as well as its length?
- If the alphabet is only lowercase ASCII, what can replace the dictionary, and does it change the big-O?
