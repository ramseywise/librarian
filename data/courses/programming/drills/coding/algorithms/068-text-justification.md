---
title: LC 68 — Text Justification
summary: 'Lay words out as fully justified lines of a fixed width, a text justification task of greedy line packing and even space padding.'
order: 35
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- math-strings
url: https://leetcode.com/problems/text-justification/
source: original
---

## Prompt

A museum label printer prints text in a fixed width of `width` characters. Write `justify(words, width)` that packs
the words into lines and pads each line with spaces so it is exactly `width` characters long, like a newspaper column.

Rules:

- Pack greedily. Put as many words on a line as fit, with at least one space between neighbours, then start a new
  line. Words keep their order and are never split.
- On every line except the last, spread the extra spaces between the words as evenly as possible. When they don't
  divide evenly, the gaps on the left get one more space each than the gaps on the right.
- A line with only one word is left aligned and padded with spaces on the right.
- The last line is left aligned: single spaces between words, padded with spaces on the right.
- Every word is non-empty and no longer than `width`. An empty word list returns `[]`.
- There can be 100,000 words. Do one pass and don't change the input.

Example: `justify(["ab", "cd", "ef", "g", "hij", "klmnopqr", "s"], 9)` is
`["ab  cd ef", "g     hij", "klmnopqr ", "s        "]`. The first line holds `ab cd ef`, 8 characters, and `g` would
make 10. It has 3 spare spaces over 2 gaps, so the left gap gets 2 and the right gap 1. The second line has one gap,
so it takes all 5 spaces. `klmnopqr` can't share a line with anything, so it is padded on the right. `s` is the last
line.

## Starter

```python
def justify(words: list[str], width: int) -> list[str]:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random
import re

example = ["ab", "cd", "ef", "g", "hij", "klmnopqr", "s"]
assert justify(example, 9) == ["ab  cd ef", "g     hij", "klmnopqr ", "s        "]
# extra spaces go to the left gaps first
tea = ["tea", "for", "two", "and", "cake", "for", "one"]
assert justify(tea, 12) == ["tea  for two", "and cake for", "one         "]
# the last line is not stretched
assert justify(["a", "b", "c", "d", "e"], 5) == ["a b c", "d e  "]
# nothing to print
assert justify([], 5) == []
# one word that fills the width exactly
assert justify(["abcde"], 5) == ["abcde"]
# a single word is padded on the right
assert justify(["hi"], 6) == ["hi    "]
# a word that exactly fills a line with the next word's single space
assert justify(["abc", "de", "f"], 6) == ["abc de", "f     "]


def check(words, width, lines):
    consumed = 0
    for index, line in enumerate(lines):
        assert len(line) == width, line
        parts = line.split()
        assert parts == words[consumed:consumed + len(parts)], line
        consumed += len(parts)
        if index == len(lines) - 1:
            # the last line is left aligned with single spaces
            assert line == " ".join(parts).ljust(width)
            continue
        # greedy: the next word would not have fitted
        assert len(" ".join(parts)) + 1 + len(words[consumed]) > width, line
        if len(parts) == 1:
            assert line == parts[0].ljust(width)
        else:
            # gaps differ by at most one, and the wider ones come first
            gaps = [len(g) for g in re.findall(r"(?<=\S)( +)(?=\S)", line)]
            assert max(gaps) - min(gaps) <= 1 and gaps == sorted(gaps, reverse=True), line
    assert consumed == len(words)


rng = random.Random(0)
for _ in range(300):
    width = rng.randint(4, 12)
    words = ["x" * rng.randint(1, width) for _ in range(rng.randint(1, 15))]
    copy = words[:]
    check(words, width, justify(words, width))
    assert words == copy
# 100,000 words: the work must stay proportional to the text, not rescan earlier lines
many = ["ab"] * 100_002
lines = justify(many, 11)
assert len(lines) == 25_001 and lines[0] == "ab ab ab ab" and lines[-1] == "ab ab".ljust(11)
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Split the job in two. First decide which words share each line, then work out the spaces for that line. Can the first
step ignore the spaces beyond the single one between words?

</details>

<details><summary>Hint 2</summary>

For a line with `k` words there are `k - 1` gaps. If `spare` is the width minus the total letters, then every gap gets
`spare // (k - 1)` spaces and the first `spare % (k - 1)` gaps get one more. The last line and one-word lines are the
special cases.

</details>

<details><summary>Hint 3</summary>

Walk with a start index. Extend `end` while `letters + (end - start) + len(words[end]) <= width`, where `letters` is
the total length of the words chosen. Use `divmod(spare, gaps)` to build the line, and check for the last line by
testing whether `end == len(words)`.

</details>

## Solution

<details><summary>Solution: pack greedily, then pad each line</summary>

Greedy packing is forced by the rules: a line takes every word that still fits with single gaps. Once a line is
chosen, its letter count and number of gaps fix how many spaces remain. `divmod` splits them into an even share and a
remainder, and giving the remainder to the leftmost gaps matches the left-heavy rule. The last line and one-word lines
skip the stretching and are left aligned. Each word is placed once, so the work is linear in the text.

```python
def justify(words: list[str], width: int) -> list[str]:
    lines: list[str] = []
    start = 0
    while start < len(words):
        end = start + 1
        letters = len(words[start])
        while end < len(words) and letters + len(words[end]) + (end - start) <= width:
            letters += len(words[end])
            end += 1
        line_words = words[start:end]
        gaps = len(line_words) - 1
        if end == len(words) or gaps == 0:
            line = " ".join(line_words)
            line += " " * (width - len(line))
        else:
            share, extra = divmod(width - letters, gaps)
            line = ""
            for k, word in enumerate(line_words[:-1]):
                line += word + " " * (share + (1 if k < extra else 0))
            line += line_words[-1]
        lines.append(line)
        start = end
    return lines
```

**Complexity**: O(total characters) time, plus O(width) per line for the padding. O(total characters) for the output.

</details>

## Notes

- **Common slip**: giving the extra spaces to the right gaps instead of the left. The first example catches it.
- **Another slip**: stretching the last line, or a line with a single word, which divides by zero or pads wrongly.
- **Follow-up**: how would the loop change if each word could be longer than `width` and had to be split with a
  hyphen?
- **Follow-up**: this greedy rule can leave ugly gaps. What would an approach that minimises the total ugliness over
  all lines need?
- Similar problem: [LeetCode 68](https://leetcode.com/problems/text-justification/).
