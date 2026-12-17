---
title: 'Group anagrams: how to think about it'
summary: 'Why a canonical key turns a pairwise comparison into a hash lookup, and what makes a key valid.'
order: 166
kind: reading
section: Coding / Dsa / Hashing / Group anagrams
source: original
---

# Group anagrams: how to think about it

## Start from the obvious

Take each word and compare it against the first word of every group so far, by sorting both and checking equality. If
none match, start a new group. With n words and up to n groups that is O(n^2 * k log k). Most of the work repeats
because each word is re-sorted many times.

## The idea

You want a value that is the same for all anagrams and different for non-anagrams. Sorted letters do it: `tone`,
`note` and `eton` all sort to `enot`. Two words are anagrams exactly when their sorted forms are equal, so the
sorted form is a canonical key. Compute it once per word and use it as a dict key whose value is the list of words with
that key.

Python dicts keep insertion order, so reading the values gives groups in order of first appearance, and appending to
each list keeps words in input order. A count of each letter, as a tuple, is another valid key and costs O(k) rather
than O(k log k) per word.

## Walk through

Input `["tone", "note", "bat", "eton", "tab", "zip"]`:

| word | key | groups after |
|------|-----|--------------|
| tone | enot | enot: tone |
| note | enot | enot: tone, note |
| bat | abt | adds abt: bat |
| eton | enot | enot: tone, note, eton |
| tab | abt | abt: bat, tab |
| zip | ipz | adds ipz: zip |

## Cost

O(n * k log k) time for n words of length up to k, from sorting each word. O(n * k) space for the keys and groups.

## Slips

- Using `sorted(word)` directly as a key. It returns a list, which is not hashable. Join it into a string or make it a
  tuple.
- Sorting the whole word list instead of each word's letters.
- Forgetting that the empty string is a valid word with an empty key.
- Using a set of letters as the key, which makes `aab` and `abb` collide.

## Go further

- Build the key from letter counts and compare the cost with sorting. When does each win?
- If words may contain any Unicode characters, what changes about the count-based key?
