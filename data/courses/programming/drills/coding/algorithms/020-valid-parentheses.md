---
title: LC 20 — Valid Parentheses
summary: 'Check that every bracket in a string of round, square and curly brackets closes in the right order, using a stack.'
order: 16
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: easy
timebox_min: 15
wiki:
- stack
url: https://leetcode.com/problems/valid-parentheses/
source: original
---

## Prompt

A template engine for invoices marks its blocks with brackets. Before rendering, it checks that the markers are
balanced. The string contains only the six characters `(`, `)`, `[`, `]`, `{` and `}`.

Write `is_balanced(marks)` returning `True` when the string is balanced and `False` otherwise. Balanced means every
opening bracket is closed by the same kind of bracket, and brackets close in the reverse of the order they opened.
This is the classic bracket matching problem.

- The empty string is balanced.
- A closing bracket with nothing open is not balanced. Neither is an opening bracket that is never closed.
- The string can be 200,000 characters long. Repeatedly deleting adjacent pairs like `()` until nothing changes is far
  too slow.

Example: `is_balanced("{[()]}")` is `True`, because each bracket closes the most recent one still open.
`is_balanced("([)]")` is `False`: the `)` arrives while `[` is the most recent open bracket.

## Starter

```python
def is_balanced(marks: str) -> bool:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert is_balanced("{[()]}") is True
assert is_balanced("([)]") is False
# empty input
assert is_balanced("") is True
# a close with nothing open
assert is_balanced(")") is False
assert is_balanced("()]") is False
# an open that is never closed
assert is_balanced("((") is False
assert is_balanced("()[") is False
# the right count but the wrong kind
assert is_balanced("(]") is False
assert is_balanced("{)") is False
# side by side and nested
assert is_balanced("()[]{}") is True
assert is_balanced("([]{()})[]") is True
# same number of opens and closes, wrong order
assert is_balanced(")(") is False


def slow(marks):
    # delete adjacent pairs until nothing is left
    while True:
        shorter = marks.replace("()", "").replace("[]", "").replace("{}", "")
        if shorter == marks:
            return marks == ""
        marks = shorter


rng = random.Random(2)
for _ in range(500):
    marks = "".join(rng.choice("()[]{}") for _ in range(rng.randint(0, 10)))
    assert is_balanced(marks) == slow(marks), marks
# the pair-deleting approach does one pass per nesting level here, so it is quadratic
assert is_balanced("(" * 100_000 + ")" * 100_000) is True
assert is_balanced("[" * 100_000 + "]" * 99_999 + ")") is False
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

When a closing bracket arrives, which opening bracket must it match? Is it the first one you saw, the last one, or any
of them?

</details>

<details><summary>Hint 2</summary>

The most recent unmatched opener is the only candidate. A structure where you add and remove only at one end gives you
exactly that. What do you do when it is empty, and what is left at the end if the string is balanced?

</details>

<details><summary>Hint 3</summary>

Keep a list as a stack. Push each opener. On a closer, fail if the stack is empty or its top is not the matching
opener, otherwise pop. A map from each closer to its opener keeps the code short. At the end the stack must be empty.

</details>

## Solution

<details><summary>Solution: a stack of open brackets</summary>

Brackets close in reverse order, so the stack top is always the one bracket the next closer is allowed to match. Each
character is pushed or popped once. Any mismatch, or a closer with an empty stack, ends the check at once. Leftover
openers at the end mean the string was never fully closed.

```python
def is_balanced(marks: str) -> bool:
    opener_for = {")": "(", "]": "[", "}": "{"}
    stack: list[str] = []
    for ch in marks:
        if ch in opener_for:
            if not stack or stack.pop() != opener_for[ch]:
                return False
        else:
            stack.append(ch)
    return not stack
```

**Complexity**: O(n) time. O(n) memory for the stack in the worst case, such as a string of only openers.

</details>

## Notes

- **Common slip**: popping on any closer without checking the kind, which treats `([)]` as balanced. The `(]` and
  `([)]` tests catch it.
- **Another slip**: returning `True` at the end without checking the stack is empty, which accepts `((`.
- **Follow-up**: how would you also report the index of the first bracket that breaks the balance? Push indices
  instead of characters.
- Similar problem: [LeetCode 20](https://leetcode.com/problems/valid-parentheses/).
