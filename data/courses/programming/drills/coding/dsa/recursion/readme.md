---
title: Recursion
summary: 'Two problems that show recursion as a tool: generating arrangements as a reference, and halving a problem to get logarithmic depth.'
order: 195
kind: reading
section: Coding / Dsa / Recursion
source: original
---

# Recursion

A recursive function solves a problem by solving a smaller copy of it. Two things decide whether that is a good idea:
the base case that stops it, and how fast the input shrinks. Removing one element per call gives deep stacks and often
exponential work; halving per call gives logarithmic depth. The problems here show both sides.

You are looking at a recursion problem when the answer for the whole input is built from the answer for a part of it,
or when you need to enumerate arrangements. Check the depth against Python's limit of about 1000 frames, and check
whether the same subproblem is solved more than once.

| Problem | Idea it drills | Time |
|---|---|---|
| [Permutation in a string](permutations-in-string/readme.md) | Recursive reference, then a counted window | O(n + m) |
| [Power of n](power-of-n/readme.md) | Halve the exponent, square the half | O(log e) |
