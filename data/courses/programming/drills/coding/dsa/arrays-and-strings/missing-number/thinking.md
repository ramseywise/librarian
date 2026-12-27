---
title: 'Missing number: how to think about it'
summary: 'Why the gap between expected and actual totals names the missing value, and how XOR does the same.'
order: 125
kind: reading
section: Coding / Dsa / Arrays and strings / Missing number
source: original
---

# Missing number: how to think about it

## Start from the obvious

For each number from 1 to n, scan the list to see whether it is there. That is O(n^2). Putting the list in a set first
brings the time to O(n) but costs O(n) space. Sorting costs O(n log n) and changes the input.

## The idea

You know exactly what the full collection would hold: 1 through n. If you can summarise the full collection and the
actual one in a single number each, the difference between the summaries reveals the missing value. The sum is the
simplest summary: 1 + 2 + ... + n is `n * (n + 1) // 2`, and removing one ticket lowers it by exactly that ticket's
number.

XOR is a second summary with the same property. A value XORed with itself is 0, so XORing 1 to n and then every ticket
cancels all the pairs and leaves only the value that appears once. In languages with fixed-width integers the XOR form
avoids overflow on very large n. Python integers do not overflow, so both are safe here.

## Walk through

Tickets `[3, 7, 1, 2, 8, 4, 5]` have length 7, so n is 8.

| quantity | value |
|----------|-------|
| expected sum 8 * 9 / 2 | 36 |
| actual sum 3+7+1+2+8+4+5 | 30 |
| missing | 6 |

## Cost

O(n) time and O(1) space, where n is the largest ticket number.

## Slips

- Using `len(tickets)` as n. The list is one short, so n is `len(tickets) + 1`.
- Starting the XOR loop at 0, or ending it at `len(tickets)`. The range must be 1 to n inclusive.
- Using float division, `n * (n + 1) / 2`. On large n it loses precision. Use `//`.
- Forgetting the one-ticket cases, where the box holds [] or a single ticket.

## Go further

- Two tickets are missing. What two quantities would let you recover both?
- The list may hold duplicates and you must find a value that is absent. Why does the sum trick stop working?
