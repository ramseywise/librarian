---
title: Contributing
summary: 'How the practice set is laid out and the rules for adding a problem: original wording, the files it needs and how its solution must run.'
order: 100
kind: reading
section: Coding / Dsa
source: original
---

# Contributing

## Layout

```
readme.md                  how to use the set
contributing.md            this file
<topic>/readme.md          what the topic's problems share, and a table of them
<topic>/<problem>/readme.md     the problem, one or two worked examples, links
<topic>/<problem>/thinking.md   how to get from brute force to the idea
<topic>/<problem>/solution.py   one clean solution that checks itself
```

Folder names are lowercase with hyphens. A topic holds problems; the `python`, `object-oriented-design` and
`system-design` topics are guides and design exercises and follow their own readmes.

## Rules for a problem

1. **Original wording and examples.** Write the scenario, the names, the inputs and the numbers yourself. Do not paste
   or lightly reword a statement, example or constraint list from a book or a practice site. If your problem resembles
   a well-known one, end the readme with `Similar problem:` and a link to it and put nothing else from that site in
   it.
2. **A precise contract.** The readme says what goes in, what comes out, how ties and empty input are handled and the
   expected complexity. A worked example must be correct; check it by running the code.
3. **Three files per problem.** `readme.md`, `thinking.md` (start from the obvious, the idea, walk through, cost,
   slips, go further) and `solution.py`.
4. **Solutions run on their own.** `solution.py` uses only the standard library, imports nothing from sibling folders
   and reads no input. Under `if __name__ == "__main__":` it asserts your example, edge cases and, where sensible, a
   seeded random comparison with a brute force, then prints `ok`. Check it with `python3 -I solution.py` from its
   folder.
5. **Docs match code.** The function names and complexity claims in the text are those of the file.
6. **Plain style.** Lines of at most 120 characters, no emoji, no invented statistics.
7. **Links are relative** and must resolve inside the set.

## Frontmatter

Every markdown file starts with these keys:

| Key | Meaning |
|---|---|
| `title` | The page title; quote it if it contains a colon |
| `summary` | One plain sentence, under 180 characters, saying what the reader learns |
| `order` | A number that fixes the reading order across the set |
| `kind` | `reading` for these pages |
| `section` | The trail the page sits under, such as `Coding / Dsa / Trees / Max depth` |
| `source` | `original` for pages written for this set |

The page body then starts with `# <title>`; a thinking page is titled `<Problem>: how to think about it`.
