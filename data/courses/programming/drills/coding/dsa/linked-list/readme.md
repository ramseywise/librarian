---
title: Linked list
summary: 'Five linked-list problems that drill pointer rewiring: carrying through digits, merging, reversing and finding loops.'
order: 169
kind: reading
section: Coding / Dsa / Linked list
source: original
---

# Linked list

A singly linked list gives you one node at a time and no index. Every problem here is solved by walking with one or two
pointers and changing `next` links carefully, usually in one pass and with O(1) extra space. The bugs are almost always
about order: overwriting a `next` before you have saved it, or reading a `next` on `None`.

You are looking at a linked-list problem when the input is a chain of nodes and the task is to reorder, combine or
inspect it without random access. A dummy head node removes the special case for the first node, and two pointers moving
at different speeds answer questions about loops and positions.

| Problem | Idea it drills | Time |
|---|---|---|
| [Add two digit lists](add-two-numbers/readme.md) | Column addition with a carry | O(max(m, n)) |
| [Cycle at index](cycle-at-index/readme.md) | Meet in the loop, reset one pointer to the head | O(n) |
| [Detect a cycle](detect-cycle/readme.md) | Fast pointer gains one node per step | O(n) |
| [Merge two sorted lists](merge-two-sorted-lists/readme.md) | Take the smaller front, dummy head | O(m + n) |
| [Reverse a linked list](reverse-linked-list/readme.md) | Reversed prefix, save `next` first | O(n) |
