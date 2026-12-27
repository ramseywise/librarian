---
title: 'Minimum window substring: how to think about it'
summary: 'Grow the right end until the window covers the requirement, then shrink the left end as far as it stays covered, and record the best.'
order: 204
kind: reading
section: Coding / Dsa / Sliding window / Minimum window substring
source: original
---

# Minimum window substring: how to think about it

## Start from the obvious

Try every start and end: O(n^2) windows, and checking one costs O(n + m) with a counter, so O(n^3) overall. Better: for
each start, extend the end until the window covers the need and stop, giving O(n^2). Still slow, and it repeats work, as
the window for start `i + 1` is nearly the window for start `i`.

## The idea

Use two pointers `left` and `right` that only move forward. Track `need`, how many of each character the window still
lacks, and `missing`, the total lacking. Expand `right` one character at a time, updating those counts. The moment
`missing` reaches 0 the window covers the requirement, so start shrinking from the left.

While the window is covering, record it if it is strictly shorter than the best so far, then drop `text[left]` and
advance `left`. Stop shrinking when removing a character makes `missing` positive again, and go back to expanding.

Why is this complete? For a fixed `right`, the best window ending there is the one with the largest valid `left`, and
shrinking finds it. If the window covers at `(left, right)` then it also covers `(left, right + 1)`, so moving `left`
forward never skips a better answer: any window starting before `left` that could still win would have been recorded
earlier. Using a strict "shorter" test means that on equal length the earlier window stays, which gives the leftmost
tie.

## Walk through

`text = "ttgcatgacgt"`, `need = "tag"`. The window `[left, right]` is shown with its text.

| right | window after growing | missing | action |
|---|---|---|---|
| 0 to 3 | `ttgc` | 1 (no a yet) | keep growing |
| 4 | `ttgca` | 0 | covers: record `ttgca` (5). Drop t: still covers, record `tgca` (4). Drop t: lacks t, stop |
| 5 | `gcat` | 0 | covers, length 4 is not shorter than 4. Drop g: lacks g, stop |
| 6 | `catg` | 0 | covers, 4 is not shorter. Drop c: still covers, record `atg` (3). Drop a: lacks a, stop |
| 7 | `tga` | 0 | covers, 3 is not shorter. Drop t: lacks t, stop |

After right = 7 the best is `atg` with length 3. No later window can beat length 3, since a cover needs three
characters, and `tga` ties but starts later, so the strict `<` keeps `atg`.

## Cost

O(n + m) time, where n is `len(text)` and m is `len(need)`: each pointer moves at most n steps and each step is O(1).
Space is O(k) for k distinct characters in `need`.

## Slips

- Recording a window only when it first covers, not after each shrink step, which returns a window that is longer than
  necessary.
- Tracking only the set of characters seen instead of counts, so `gg` is satisfied by one `g`.
- Letting `missing` change for characters that are not in `need`, or for surplus copies of a needed one.
- Using `<=` when comparing lengths, which moves the answer to a later window on ties.

## Go further

- How would you return the start index and length instead of the substring, and what changes if you want the longest
  window that lacks a character?
- What if `need` is huge and the alphabet is Unicode: which data structure keeps the counts cheap?
