---
title: 'Unique characters in string: how to think about it'
summary: 'Why a seen-set gives a linear check, and why a small alphabet caps how long a unique string can be.'
order: 135
kind: reading
section: Coding / Dsa / Arrays and strings / Unique characters in string
source: original
---

# Unique characters in string: how to think about it

## Start from the obvious

Compare every pair of positions. For n characters that is about n * (n - 1) / 2 comparisons, so O(n^2) time and O(1)
space. It works and is a good reference to test against, but it is slow for long strings.

## The idea

A repeat means that when you reach some character, it has already appeared earlier. So remember what you have seen.
Walk left to right with a set: if the current character is in the set, return `False`; otherwise add it. If the loop
finishes, every character was new when it arrived, so all are different.

The invariant is that after processing the first k characters, the set holds exactly those k characters, all different.
Set lookups and inserts are O(1) on average, so the whole walk is O(n).

There is also a cap. If the alphabet has only 26 letters, any string longer than 26 must repeat, by the pigeonhole
principle. So with a small known alphabet the loop never runs more than 26 steps before it either finishes or fails.

## Walk through

Text `kiosk`:

| char | in set before? | set after |
|------|----------------|-----------|
| k | no | k |
| i | no | k i |
| o | no | k i o |
| s | no | k i o s |
| k | yes, return False | |

## Cost

O(n) time and O(min(n, a)) space, where n is the length of the string and a is the size of the alphabet.

## Slips

- Lowercasing the string when the problem says case matters, or the reverse.
- Building the set from the whole string and comparing `len(set(text)) == len(text)`. That is correct, but it does not
  stop early on a long string with a repeat at the start.
- Skipping spaces or punctuation without being asked.
- Sorting the string and checking neighbours, which costs O(n log n) and is only worth it when extra space is banned.

## Go further

- If the string holds only lowercase letters, how would a single integer replace the set?
- How would you do it with no extra data structure at all, and what time does that cost?
