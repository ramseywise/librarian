---
title: Arrays and strings
summary: 'Seventeen array and string problems that drill one-pass scans, two pointers, sliding windows, running totals and in-place rearranging.'
order: 101
kind: reading
section: Coding / Dsa / Arrays and strings
source: original
---

# Arrays and strings

Most problems here give you a flat sequence and ask for one number, one index or one rearranged list. The brute force
looks at every pair or every window and costs O(n^2) or worse. The practice is spotting the quantity you can carry
from one step to the next, so a single pass is enough: a running sum, a last-seen index, a maximum so far, or a pair
of pointers that only move forward.

You can recognise the family by the input and the target. A sequence of values or characters, a question about a
contiguous stretch, a prefix or suffix, or "do it in place with constant extra space" all point here. Ask first what
information about the part you have already read would let you answer for the next element, then check what happens at
the edges: empty input, one element, all equal, negatives.

| Problem | Idea it drills | Time |
|---------|----------------|------|
| [Diagonal traverse](diagonal-traverse/readme.md) | Compute each anti-diagonal's row range instead of simulating turns | O(rows * cols) |
| [Equilibrium point](equilibrium-point/readme.md) | Right sum = total - left - self, so one running total | O(n) |
| [First missing positive](first-missing-positive/readme.md) | Use the array as its own table: value v lives at index v - 1 | O(n) |
| [Four sum](four-sum/readme.md) | Sort, fix two values, close in with two pointers, skip duplicates | O(n^3) |
| [Leaders in array](leaders-in-array/readme.md) | Scan from the right carrying the maximum seen | O(n) |
| [Longest substring without repeating](longest-substring-without-repeating/readme.md) | Sliding window with a last-seen index | O(n) |
| [Maximum gap](maximum-gap/readme.md) | Pigeonhole buckets, compare bucket edges only | O(n) |
| [Maximum of subarrays](maximum-of-subarrays/readme.md) | Monotonic deque of window candidates | O(n) |
| [Maximum sum increasing subsequence](maximum-sum-increasing-subsequence/readme.md) | Table of best sum ending at each index | O(n^2) |
| [Maximum sum subarray](maximum-sum-subarray/readme.md) | Running best sum that restarts when it turns negative | O(n) |
| [Minimum platforms](minimum-platforms/readme.md) | Sort arrivals and departures, count overlapping intervals | O(n log n) |
| [Missing number](missing-number/readme.md) | Compare an expected total with the actual one | O(n) |
| [Parenthesis checker](parenthesis-checker/readme.md) | A stack matches the most recent opener | O(n) |
| [Sort 0s 1s 2s](sort-0s-1s-2s/readme.md) | Three-way partition with three pointers in one pass | O(n) |
| [String compression](string-compression/readme.md) | Read and write pointers over runs, in place | O(n) |
| [Subarray with given sum](subarray-with-given-sum/readme.md) | Sliding window or prefix sums over a contiguous stretch | O(n) |
| [Unique characters in string](unique-characters-in-string/readme.md) | Track what has been seen, or compare against a sorted order | O(n) |
