---
title: LC 32 — Longest Valid Parentheses
summary: 'Find the length of the longest well-formed run of round brackets inside a string, using a stack of indices.'
order: 20
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- stack
url: https://leetcode.com/problems/longest-valid-parentheses/
source: original
---

## Prompt

A sensor logs each tick as `(` when a door opens and `)` when it closes. Because the log has glitches, some ticks have
no partner. You want the longest stretch of the log that is a clean sequence of open and close pairs. This is the
longest valid parentheses problem.

Write `longest_clean_run(ticks)` returning the length of the longest contiguous substring of `ticks` that is balanced.
Balanced means every `(` has a later matching `)`, every `)` has an earlier matching `(`, and the pairs nest properly.

- `ticks` contains only `(` and `)`.
- The answer is a contiguous stretch, so two separate balanced pieces only count together when nothing sits between
  them.
- An empty string, or one with no pair at all, gives 0.
- The log can have 200,000 ticks. Checking every substring is far too slow. Aim for linear time.

Example: `longest_clean_run(")()())")` is `4`. The stretch `()()` at positions 1 to 4 is balanced. The `)` at
positions 0 and 5 have no partner.

## Starter

```python
def longest_clean_run(ticks: str) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert longest_clean_run(")()())") == 4
# nothing to match
assert longest_clean_run("") == 0
assert longest_clean_run("((((") == 0
assert longest_clean_run("))))") == 0
# a lone pair
assert longest_clean_run("()") == 2
# a break splits two good pieces: the total of matched pairs is 4 but the best run is 2
assert longest_clean_run("()(()") == 2
# pieces that touch must be added together
assert longest_clean_run("()(())") == 6
assert longest_clean_run("(()())") == 6
# a stray close in the middle cuts the run
assert longest_clean_run("()())()()()") == 6
# an unmatched open at the front
assert longest_clean_run("(()") == 2
assert longest_clean_run("((()()") == 4


def slow(ticks):
    best = 0
    for i in range(len(ticks)):
        depth = 0
        for j in range(i, len(ticks)):
            depth += 1 if ticks[j] == "(" else -1
            if depth < 0:
                break
            if depth == 0:
                best = max(best, j - i + 1)
    return best


rng = random.Random(6)
for _ in range(500):
    ticks = "".join(rng.choice("()") for _ in range(rng.randint(0, 16)))
    assert longest_clean_run(ticks) == slow(ticks), ticks
# trying every start is quadratic: 200,000 ticks is 20 billion steps
assert longest_clean_run("()" * 100_000) == 200_000
assert longest_clean_run("(" * 100_000 + ")" * 100_000) == 200_000
assert longest_clean_run("()" * 50_000 + ")" + "()" * 40_000) == 100_000
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

When you match a `)` with a `(`, the clean run that ends here starts right after the last thing that is not part of a
clean run. What is that last thing, and how can you keep track of it?

</details>

<details><summary>Hint 2</summary>

Use a stack of indices. Unmatched `(` and unmatched `)` both act as barriers. After you pop to match a `)`, the new
top of the stack is the nearest barrier to the left of the run.

</details>

<details><summary>Hint 3</summary>

Start the stack with `-1` as a barrier. For each index `i`: if it is `(`, push `i`. If it is `)`, pop. If the stack is
now empty, push `i` as a new barrier. Otherwise the run length is `i - stack[-1]`, and you keep the maximum.

</details>

## Solution

<details><summary>Solution: a stack of barriers</summary>

The stack always holds the indices of unmatched `(` characters on top of one bottom barrier, which is either `-1` or
the last unmatched `)`. When a `)` matches, everything from just after the new stack top up to `i` is balanced,
because the only unmatched characters are at or before the top. So `i - stack[-1]` is the length of the clean run
ending at `i`. If the pop empties the stack, the `)` had no partner and becomes the new bottom barrier.

```python
def longest_clean_run(ticks: str) -> int:
    best = 0
    stack = [-1]
    for i, ch in enumerate(ticks):
        if ch == "(":
            stack.append(i)
        else:
            stack.pop()
            if not stack:
                stack.append(i)
            else:
                best = max(best, i - stack[-1])
    return best
```

**Complexity**: O(n) time, as each index is pushed and popped at most once. O(n) memory in the worst case.

</details>

## Notes

- **Common slip**: counting the number of matched pairs and doubling it. It gives 4 for `()(()`, where the best
  contiguous run is 2. The `()(()` test catches it.
- **Another slip**: leaving out the `-1` barrier, so the first run has nothing to measure from and `()` comes out as 1
  or crashes.
- **Follow-up**: this can be done with two counters and no stack, by scanning left to right and then right to left.
  Why does the second pass matter?
- Similar problem: [LeetCode 32](https://leetcode.com/problems/longest-valid-parentheses/).
