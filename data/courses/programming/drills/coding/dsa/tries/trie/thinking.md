---
title: Trie
summary: 'A trie spends memory to make every word and prefix question cost only the length of the question, not the size of the dictionary.'
order: 229
kind: reading
section: Coding / Dsa / Tries / Trie
source: original
---

# Trie: how to think about it

## Start from the obvious

Keep the words in a set. `search` is O(L) to hash the word, which is fine. But `starts_with` and `count_prefix` have to
test every stored word, O(n * L) for n words. A sorted list plus binary search improves the prefix test to O(L log n)
but still makes counting awkward, and inserts shift items.

## The idea

Give each node a dictionary from a letter to the next node. Inserting a word follows or creates one node per letter, so
two words with the same first k letters share their first k nodes. A prefix question is the same walk: if you can
follow every letter, a stored word runs through that point (for `starts_with`); if you cannot, none does.

Two extra fields turn that into the full interface. `is_word` marks a node where a word ends, which separates `ca`
(only a path) from `car` (a word). `passing` counts how many words went through a node, so `count_prefix` is the count
stored at the node where the prefix ends. Because `insert` first checks `search` and returns on a repeat, a word is
never counted twice. The invariant: `passing` on a node equals the number of distinct stored words that have the
node's path as a prefix.

## Walk through

Inserting `cat`, `car`, `card`, `dog` builds these counts:

| path | passing | is_word |
|---|---|---|
| c | 3 | no |
| ca | 3 | no |
| cat | 1 | yes |
| car | 2 | yes |
| card | 1 | yes |
| d, do, dog | 1 each | only dog |

So `count_prefix("ca")` reads 3, and `search("ca")` ends on a node whose `is_word` is false, giving `False`.

## Cost

L is the length of the word or prefix. Each operation takes O(L) time. Space is O(total letters stored) in the worst
case, with one node and one dictionary entry per distinct prefix. Shared prefixes reduce this.

## Slips

- Returning `True` from `search` as soon as the walk succeeds, without checking `is_word`. That turns `search("ca")`
  into `True`.
- Incrementing the counts again on a repeated insert, so `count_prefix` reports words that are not distinct.
- Forgetting that `starts_with("")` is `True`, because the walk ends at the root having read nothing.
- Using a fixed list of 26 children and indexing with a non-lowercase character.

## Go further

- How would you list every word under a prefix, in alphabetical order?
- How would you support `remove`, and when can you free a node?
