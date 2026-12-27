---
title: Moving average of a stream
summary: 'Report the average of the last k numbers seen so far after each new reading, using a queue and a running sum.'
order: 193
kind: reading
section: Coding / Dsa / Queues / Moving average
source: original
---

# Moving average of a stream

## Problem

A temperature probe sends one integer reading at a time. Write a class `MovingAverage` with `MovingAverage(size)`
(`size >= 1`) and a method `add(value) -> float` that records the reading and returns the average of the most recent
`size` readings.

- Until `size` readings have arrived, average over the readings received so far.
- Readings are integers, positive or negative.
- Keep the sum as an integer and divide once per call, so there is no drift from repeated float updates.
- Expected: O(1) time per call and O(size) space. Do not re-add the whole window on every call.

## Example

With `size = 3`, adding `4, 8, 6, 10` returns `4.0`, `6.0`, `6.0`, `8.0`.

The second call averages `4` and `8` (only two readings), the third averages `4, 8, 6`, and the fourth drops the `4`
and averages `8, 6, 10`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode moving average from data
stream](https://leetcode.com/problems/moving-average-from-data-stream/).
