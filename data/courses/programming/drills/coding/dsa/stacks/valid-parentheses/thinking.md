---
title: 'Valid brackets: how to think about it'
summary: 'The bracket that closes next must be the one opened last, which is exactly what a stack returns.'
order: 211
kind: reading
section: Coding / Dsa / Stacks / Valid parentheses
source: original
---

# Valid brackets: how to think about it

## Start from the obvious

Repeatedly delete the innermost matched pairs: find `()`, `[]` or `{}` next to each other, remove them, and repeat until
nothing changes. The string is balanced if it ends empty. It works, but each removal rescans or rebuilds the string, so
a
deeply nested input such as `((((...))))` takes O(n^2) time. Counting each bracket type separately is faster but wrong:
it accepts `([)]`.

## The idea

Nesting means last opened, first closed. When you meet a closer, the only bracket it may legally close is the most
recently opened one that is still unclosed. A stack stores the unclosed openers with the newest on top, so the check is
`pop` and compare.

Scan left to right. On an opener, push it. On a closer, fail if the stack is empty (nothing to close) or if the popped
opener is not the partner of this closer. Ignore every other character. At the end the stack must be empty, otherwise
some opener was never closed. The invariant is that the stack always holds the unclosed openers of the prefix scanned so
far, in order, and the prefix has had no mismatch.

Store the partner of each closer in a dictionary, `{")": "(", "]": "[", "}": "{"}`. A character is a closer if it is a
key, and an opener if it is one of the values.

## Walk through

`a[(b)]{c`:

| char | action | stack after |
|---|---|---|
| a | ignore | empty |
| [ | push | [ |
| ( | push | [ ( |
| b | ignore | [ ( |
| ) | pop `(`, matches | [ |
| ] | pop `[`, matches | empty |
| { | push | { |
| c | ignore | { |

The text ends with `{` still on the stack, so the result is `False`. For `([)]`: push `(`, push `[`, then `)` pops `[`,
which is not its partner, so it fails at once.

## Cost

O(n) time for n characters, since each character is pushed and popped at most once. Space is O(n) in the worst case, for
an input that is all openers; it is O(depth of nesting) in general.

## Slips

- Returning `True` as soon as the scan ends without checking that the stack is empty.
- Popping from an empty list on a stray closer, which raises `IndexError` instead of returning `False`.
- Comparing only that the popped item is any opener, not the matching one.
- Treating other characters as errors. Here they are ignored.

## Go further

- How would you report the index of the first bracket that breaks the balance?
- What is the minimum number of brackets you must add to make a string balanced, and does it need a stack at all?
