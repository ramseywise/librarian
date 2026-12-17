---
title: Greedy
summary: 'Make the locally best choice at each step and show it never hurts; two problems where that is provably enough.'
order: 159
kind: reading
section: Coding / Dsa / Greedy
source: original
---

# Greedy

A greedy algorithm commits to one choice at each step, never reconsiders, and still ends with an optimal answer. That is
unusual, so the work is in the proof: show that after the greedy choice, an optimal solution still exists. The usual
tool is an exchange argument, where you take any optimal solution, swap in the greedy choice, and show it is no worse.

Recognise a candidate by a sorting key or a running maximum that seems to settle each decision. Be suspicious if you
cannot say why the choice is safe; coin change with awkward values is the classic case where "take the biggest" fails.

| Problem | The idea it drills | Time |
|---|---|---|
| [Activity selection](activity-selection/readme.md) | Sort by end time and take what fits; an exchange argument shows it is optimal | O(n log n) |
| [Jump game](jump-game/readme.md) | Track the farthest reachable stone and stop at the first gap | O(n) |
