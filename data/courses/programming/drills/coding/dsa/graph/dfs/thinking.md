---
title: 'Dfs: how to think about it'
summary: 'How a stack and a seen set reproduce the order of a recursive depth-first walk without recursion.'
order: 156
kind: reading
section: Coding / Dsa / Graph / Dfs
source: original
---

# Dfs: how to think about it

## Start from the obvious

Follow every link from every page, with no memory. On a graph with a cycle this never ends, and on a graph with many
paths to the same page it revisits that page once per path. You need a record of what you have seen.

## The idea

The natural form is recursive: visit a page, then for each link not yet seen, visit it. Recursion is really a stack of
"pages I have started and must come back to". Make that stack explicit and the same walk runs in a loop. Pop a page. If
it was seen, skip it. Otherwise record it, and push its links so the first listed link ends up on top, which means
pushing them in reverse. Then the next pop is the first link, exactly as in the recursive version.

Pushing is not marking. A page can be pushed several times before it is first popped, for example `d` is pushed from
both `b` and `c`. So the seen check happens at pop time. If you marked pages at push time you would get a valid
traversal but a different order, since a page would be claimed by whichever neighbour pushed it first, not by the
deepest path.

## Walk through

Graph from the readme, start `a`:

| Pop | Action | Stack after (top on right) | Order so far |
|---|---|---|---|
| a | visit, push c, b | c, b | a |
| b | visit, push d | c, d | a, b |
| d | visit, push a | c, a | a, b, d |
| a | seen, skip | c | a, b, d |
| c | visit, push e, d | e, d | a, b, d, c |
| d | seen, skip | e | a, b, d, c |
| e | visit | empty | a, b, d, c, e |

## Cost

Time is `O(V + E)` where `V` is the number of reachable pages and `E` the number of their links: each link causes at
most one push. Space is O(V + E) in the worst case for the stack, plus O(V) for the seen set.

## Slips

- Pushing the links in listed order, so the last link is visited first and the order is reversed from the contract.
- Marking seen at push time, which changes the order on any graph where two paths meet.
- Forgetting `graph.get(node, [])`, and crashing on a page that has no entry.
- Using recursion on a long chain and hitting the recursion limit at a depth near 1000.

## Go further

- Report the order in which pages are finished (post-order) instead of first seen. Where does it matter?
- Detect a cycle reachable from `start`. What extra state does each page need?
- How would you list every page in the graph, including those not reachable from one start?
