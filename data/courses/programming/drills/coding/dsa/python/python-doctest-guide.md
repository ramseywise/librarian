---
title: Python doctest guide
summary: 'How to write examples inside docstrings that Python checks for you, the output rules that trip people up, and how to run them.'
order: 185
kind: reading
section: Coding / Dsa / Python
source: original
---

# Python doctest guide

A doctest is an example in a docstring that Python runs and compares with the output you wrote. It keeps documentation
honest and gives you a quick check while you work out a solution. The runnable demo is
[doctest_demo.py](doctest_demo.py); `python3 doctest_demo.py` prints `ok`.

## The format

Lines that start with `>>> ` are code. The lines under them, up to a blank line or the next `>>>`, are the exact
expected output. A value that the interpreter would echo shows as its `repr`.

```python
def double(x):
    """Return x twice.

    >>> double(4)
    8
    >>> double("ab")
    'abab'
    """
    return x * 2
```

Note the quotes in the second expected line: doctest compares the `repr`, so a string shows with quotes.

## Running them

- From inside the file: `import doctest` then `doctest.testmod()`, as the demo does. It returns the counts of failed
  and attempted examples.
- From the command line: `python3 -m doctest -v doctest_demo.py` prints every example, or without `-v` prints only
  failures.

Silence means every example passed.

## Things that trip people up

- **A call that returns `None` prints nothing.** In the demo, `first_repeat([])` has no expected line. Use `... is
  None` and expect `True` when you want to be explicit.
- **Exceptions** are matched on the traceback header and the last line, so write `Traceback (most recent call last):`,
  an indented `...`, then the exception line, as `split_ints` does.
- **Whitespace and ordering matter.** Compare sets and dicts via `sorted(...)` or `==`, since printing a set may
  change order.
- **Floating point** output is compared as text. Round the value or test with `abs(a - b) < 1e-9` and expect `True`.
- **Addresses and ids** in a `repr` change between runs. Do not print them.

## When to use them

Doctests are good for small pure functions: a few input and output pairs sit next to the code. For larger checks,
random tests against a brute force, or setup that needs many lines, use plain `assert` statements under `if __name__
== "__main__":` like the solutions in this set.
