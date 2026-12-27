---
title: 'Parenthesis checker: how to think about it'
summary: 'Why a stack of unclosed openers is exactly the state you need, and where each failure case shows up.'
order: 127
kind: reading
section: Coding / Dsa / Arrays and strings / Parenthesis checker
source: original
---

# Parenthesis checker: how to think about it

## Start from the obvious

Count each kind of bracket and check that opens equal closes. That passes `([)]` and also `)(`, so counts are not
enough. Another brute force is to delete adjacent matched pairs such as `()` over and over until nothing changes; the
text is balanced if nothing remains. That works but may rescan the text O(n) times, giving O(n^2).

## The idea

When a closer arrives, it has only one legal partner: the most recently opened bracket that is still open. So keep the
open brackets in a stack. Push each opener. On a closer, pop the top and require it to be the matching kind. Anything
else is a failure: an empty stack means a closer with no opener, and a different kind on top means crossed nesting.

At the end the stack must be empty, otherwise some opener was never closed. The stack always holds the open brackets in
order from outermost to innermost, which is the only information needed to judge the next closer.

## Walk through

Text `{a[b(c)]d}`, showing the stack after each bracket (letters change nothing):

| char | action | stack |
|------|--------|-------|
| { | push | { |
| [ | push | { [ |
| ( | push | { [ ( |
| ) | pop ( matches | { [ |
| ] | pop [ matches | { |
| } | pop { matches | empty |

The stack is empty at the end, so the text is balanced. For `([)]`, the `)` pops `[`, which is not `(`, so the
check fails at the third bracket.

## Cost

O(n) time and O(n) space for n characters; the stack can hold every character when the text is all openers.

## Slips

- Popping from an empty stack and crashing. Test for empty first.
- Returning `True` as soon as the loop ends without checking that the stack is empty, which accepts `((`.
- Pushing the closer's expected opener on a mismatch instead of failing. Once a closer mismatches, stop.
- Treating letters or spaces as brackets and failing on them.

## Go further

- Return the index of the first character that makes the text unbalanced.
- Add a fourth pair, `<` and `>`, that only counts inside quotes. What state do you add?
- Can you do it in O(1) space if only one kind of bracket exists?
