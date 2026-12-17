"""Check that (), [] and {} are balanced and correctly nested, ignoring other characters, with a stack."""
from __future__ import annotations

import random

PARTNER = {")": "(", "]": "[", "}": "{"}
OPENERS = set(PARTNER.values())


def is_balanced(s: str) -> bool:
    stack: list[str] = []
    for ch in s:
        if ch in OPENERS:
            stack.append(ch)
        elif ch in PARTNER:
            # A closer may only close the newest unclosed opener.
            if not stack or stack.pop() != PARTNER[ch]:
                return False
    return not stack


def is_balanced_by_removal(s: str) -> bool:
    """Quadratic reference: strip the characters that are not brackets, then delete adjacent pairs until stable."""
    s = "".join(c for c in s if c in OPENERS or c in PARTNER)
    while True:
        shorter = s.replace("()", "").replace("[]", "").replace("{}", "")
        if shorter == s:
            return s == ""
        s = shorter


if __name__ == "__main__":
    assert is_balanced("f(a[1], {k: 2})") is True
    assert is_balanced("a[(b)]{c") is False
    assert is_balanced("(]") is False
    assert is_balanced(")") is False
    assert is_balanced("((") is False
    assert is_balanced("([)]") is False
    assert is_balanced("") is True
    assert is_balanced("no brackets here") is True
    assert is_balanced("{[()]}") is True
    assert is_balanced("()[]{}") is True

    rng = random.Random(16)
    for _ in range(1000):
        s = "".join(rng.choice("()[]{}x") for _ in range(rng.randint(0, 10)))
        assert is_balanced(s) == is_balanced_by_removal(s), s
    print("ok")
