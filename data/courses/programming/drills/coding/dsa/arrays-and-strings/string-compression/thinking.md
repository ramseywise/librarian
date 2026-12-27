---
title: 'String compression: how to think about it'
summary: 'Why a read pointer and a write pointer can share one list safely, and how multi-digit counts fit.'
order: 131
kind: reading
section: Coding / Dsa / Arrays and strings / String compression
source: original
---

# String compression: how to think about it

## Start from the obvious

Build a new list: group equal neighbours, append the letter and the digits of the count. That is O(n) time, but it uses
O(n) extra space, and the point of the exercise is to do it inside the same list.

## The idea

Use two pointers over one list. `read` scans ahead to find the end of the current run. `write` marks where the next
output cell goes. For each run you write the letter and, if the run is longer than 1, the digits of its length.

Overwriting is safe because `write` never gets ahead of `read`. A run of length 1 writes one cell and consumed one. A
run of length 2 to 9 writes two cells and consumed at least two. A run of length 10 to 99 writes at most three cells and
consumed at least 10. In general the output for a run is never longer than the run itself, so you never overwrite a cell
you have not read. The count's digits come from `str(run)`, which handles lengths of any size.

## Walk through

On `a a b c c c`:

| run | read ends at | cells written | write after |
|-----|--------------|---------------|-------------|
| a a | 2 | a, 2 | 2 |
| b | 3 | b | 3 |
| c c c | 6 | c, 3 | 5 |

The list now begins `a 2 b c 3` and 5 is returned. Twelve `x` cells give one run of 12, written as `x`, `1`, `2`,
so the result is 3.

## Cost

O(n) time and O(1) extra space for n characters. The temporary string for the count has at most a few digits.

## Slips

- Writing the count as one cell, like `"12"`, instead of one cell per digit.
- Writing a `"1"` after a run of length 1.
- Forgetting the last run, which happens if you only flush a run when the next letter differs.
- Returning the length of the original list rather than `write`.

## Go further

- Can you write the counts into the list from the right so that decoding in place is also possible?
- What guarantees that the compressed form is never longer than the input?
