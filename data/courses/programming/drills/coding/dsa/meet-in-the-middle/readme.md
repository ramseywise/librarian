---
title: Meet in the middle
summary: 'Split a search into two halves, solve each, and join them with a hash lookup to halve the exponent.'
order: 180
kind: reading
section: Coding / Dsa / Meet in the middle
source: original
---

# Meet in the middle

The pattern splits a problem whose condition is a sum, or another combination of independent parts, into two halves. You
enumerate everything on each side, store one side in a hash map, and for each item on the other side look up what
completes it. Work that would be n^k for k nested choices becomes about n^(k/2) on each side, paid for with memory to
hold one side.

Look for it when the brute force has a high power or an exponential in its cost, the parts contribute independently,
and the target is an equality you can rearrange as "left part equals the negation of the right part". If the parts
interact, the halves cannot be solved separately and the pattern does not apply.

| Problem | The idea it drills | Time |
|---------|--------------------|------|
| [Four sum count](four-sum-count/readme.md) | Hash pair sums of one half, look up the other | O(n^2) |
