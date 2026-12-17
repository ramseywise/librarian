---
title: Object oriented design
summary: 'A method for object-design questions: clarify, list nouns and actions, assign state and rules, then test the model with a few scenarios.'
order: 183
kind: reading
section: Coding / Dsa / Object oriented design
source: original
---

# Object oriented design

An object-design question gives you a small real-world system and asks for classes, fields and methods. The marking is
about how you think: whether you ask what is in scope, find the real entities, put each rule in the right place and
notice where the design would break. Code is optional, but a small runnable model proves the design holds together.

## A method that works

1. **Clarify.** Ask who the users are, what the main operations are and what is out of scope. Write the settled
   requirements down. See the [parking lot requirements](../system-design/parking-lot/requirements.md) for an example.
2. **Find nouns and verbs.** Nouns become candidate classes, verbs become methods. Drop nouns that have no state or
   behaviour of their own.
3. **Give state to one owner.** Each fact lives in exactly one place. If two structures must agree (an index and a
   list), name the one method that updates both.
4. **Put each rule where its data is.** "Does it fit?" belongs next to the size, "what does it cost?" in a pricing
   object, not scattered through the entry flow.
5. **Prefer data over inheritance** when subclasses would differ only by a value. Use an interface where behaviour must
   be swapped, such as a pricing policy.
6. **Walk through scenarios.** Run the happy path, then the full lot, the empty case, a repeat call, a late arrival.
7. **Name the trade-offs** and the first change you would make at ten times the scale.

## Practise

- [Parking lot](../system-design/parking-lot/readme.md): a design discussion with no code. Focus on spot allocation and
  pricing.
- [Amazon locker](../system-design/amazon-locker/readme.md): the same shape with a runnable Java model. Run it, then
  change the allocation rule and make the checks catch the change.

Common mistakes: a class for every noun, a "manager" that does everything, state copied in two places, and no answer to
"what happens when it is full?".
