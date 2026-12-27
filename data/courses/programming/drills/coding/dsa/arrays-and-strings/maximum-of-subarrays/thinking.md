---
title: 'Maximum of subarrays: how to think about it'
summary: 'Learn the monotonic deque, which keeps only the indices that could still become a window maximum and so answers each window in constant time.'
order: 117
kind: reading
section: Coding / Dsa / Arrays and strings / Maximum of subarrays
source: original
---

# Maximum of subarrays: how to think about it

## Start from the obvious

For each window, call `max` on its `k` values. There are `n - k + 1` windows, so the cost is O(n * k). When `k` is
close to `n / 2` that is quadratic. A heap helps a bit (O(n log n)) but needs lazy deletion of values that have left
the window. Both approaches forget something obvious: neighbouring windows share `k - 1` values.

## The idea

Suppose the new value `x` arrives and an older value `y <= x` is still in the window. Then `y` can never be the
maximum of any future window: `x` is to its right, so `x` stays in every window that contains `y`, and it is at least
as large. So `y` is useless and can be discarded at once.

Keep a deque of indices whose values are strictly decreasing from front to back. On each new element, pop from the
back while the back value is `<= x`, then push the new index. The front of the deque is then the maximum of the
current window, because everything that could beat it was either removed for being smaller than a later value, or
is the front itself. One more rule handles expiry: if the front index is `<= i - k`, it has slid out of the window,
so pop it from the front. Each index is pushed once and popped at most once, which gives linear time overall even
though there is a `while` loop inside the `for`.

Store indices, not values, so you can tell when the front has expired.

## Walk through

`nums = [4, 2, 12, 3, 8, 1, 9, 5]`, `k = 3`. The deque holds indices, shown with their values.

| i | x | deque after (values) | output |
|---|---|----------------------|--------|
| 0 | 4 | 4 | |
| 1 | 2 | 4, 2 | |
| 2 | 12 | 12 | 12 |
| 3 | 3 | 12, 3 | 12 |
| 4 | 8 | 12, 8 | 12 |
| 5 | 1 | 8, 1 | 8 |
| 6 | 9 | 9 | 9 |
| 7 | 5 | 9, 5 | 9 |

At `i = 5` the 12 (index 2) has expired because `2 <= 5 - 3`, so 8 becomes the front.

## Cost

Time is O(n) for n readings, since every index enters and leaves the deque once. Extra space is O(k) for the deque.

## Slips

- Storing values instead of indices, so you cannot tell whether the front has left the window.
- Popping with `<` instead of `<=`: equal values then pile up, and while the answer stays right, the deque is no
  longer strictly decreasing and expiry becomes harder to reason about.
- Dropping the expiry check, so a large old value keeps winning after it has left the window.
- Emitting a result before `i >= k - 1`, so the first windows are incomplete.

## Go further

- How would you find the minimum of each window instead, and could one deque serve both?
- What changes if the window is defined by a time span rather than a count?
