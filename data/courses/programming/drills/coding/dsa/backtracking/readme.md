---
title: Backtracking
summary: 'Build answers one choice at a time, undo the choice, and try the next; three problems that drill that loop.'
order: 136
kind: reading
section: Coding / Dsa / Backtracking
source: original
---

# Backtracking

Every problem here asks for all the answers, not one: all balanced bracket strings, all letter combinations, all
orderings. The shape is the same each time. You build a partial answer, make one choice, recurse, then undo that choice
and try the next one. The recursion tree is the set of answers, so the cost is set by how many answers there are.

You can spot the family by the words "list every", "generate all" or "return all". The skill is deciding which choices
are legal at each step, so dead branches are cut early instead of being built and thrown away.

| Problem | The idea it drills | Time |
|---|---|---|
| [Generate parenthesis](generate-parenthesis/readme.md) | Prune with two counters so only legal prefixes grow | O(n * C(n)), C(n) the Catalan number |
| [Letter combination of digits](letter-combination-of-digits/readme.md) | One recursion level per input position, loop over that position's options | O(k^n * n) |
| [Permutations](permutations/readme.md) | Track which items are used, choose any unused one next | O(n * n!) |
