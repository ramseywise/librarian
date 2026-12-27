---
title: Min stack
summary: 'Design a stack that returns its smallest item in constant time by storing the running minimum next to each value.'
order: 208
kind: reading
section: Coding / Dsa / Stacks / Min stack
source: original
---

# Min stack

## Problem

A pallet stack in a warehouse is built one crate at a time, and the foreman wants to know the lightest crate currently
on
it at any moment. Write a class `MinStack` with:

- `push(x)`: place `x` on top.
- `pop() -> int`: remove and return the top item.
- `top() -> int`: return the top item without removing it.
- `minimum() -> int`: return the smallest item currently on the stack.

All four operations must run in O(1) time. `pop`, `top` and `minimum` on an empty stack raise `IndexError`. Duplicate
values are allowed, and the minimum must stay correct when a duplicate of the minimum is popped.

## Example

`push(5)`, `push(3)`, `push(7)`, `push(3)`: `minimum()` is `3`. Then `pop()` returns `3` and `minimum()` is still `3`,
because the first 3 is still on the stack. `pop()` returns `7`, `pop()` returns `3`, and now `minimum()` is `5`.

## Files

- [solution.py](solution.py)
- [how to think about it](thinking.md)

Similar problem: [LeetCode min stack](https://leetcode.com/problems/min-stack/).
