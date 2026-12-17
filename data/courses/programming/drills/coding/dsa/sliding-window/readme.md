---
title: Sliding window
summary: 'Three problems where a window over a sequence moves forward and its state is updated by what enters and what leaves.'
order: 200
kind: reading
section: Coding / Dsa / Sliding window
source: original
---

# Sliding window

A window is a contiguous range `[left, right]` of an array or string. Instead of recomputing a property of every range
from scratch, you move the window forward and update a small piece of state: a sum, or a table of character counts. Each
step costs O(1), so the whole scan is O(n) where the naive version is O(n * k) or worse.

There are two shapes. A fixed-size window moves both ends together and is used when the question names a length k. A
variable-size window grows the right end until a condition holds, then shrinks the left end while it still holds. Look
for
the words "consecutive", "contiguous", "substring" or "subarray" together with a sum, a count or a coverage condition.

| Problem | Idea it drills | Time |
|---|---|---|
| [Maximum average subarray](maximum-average-subarray-1/readme.md) | Fixed window, best sum | O(n) |
| [Minimum window substring](minimum-window-substring/readme.md) | Grow until covered, shrink while covered | O(n + m) |
| [Averages of every window of size k](subarray-average-size-k/readme.md) | Fixed window, emit every average | O(n) |
