"""Check whether a text has a substring that is a rearrangement of a pattern, with a fixed-size window."""
from __future__ import annotations

import random
from collections import Counter


def has_permutation(pattern: str, text: str) -> bool:
    m = len(pattern)
    if m > len(text):
        return False
    need = Counter(pattern)
    missing = m  # characters the window still lacks in total
    for i, ch in enumerate(text):
        if need[ch] > 0:
            missing -= 1
        need[ch] -= 1
        if i >= m:
            gone = text[i - m]
            need[gone] += 1
            # Only a character the pattern actually needs can make the window lack something again.
            if need[gone] > 0:
                missing += 1
        if missing == 0:
            return True
    return False


def arrangements(chars: str) -> set[str]:
    """Every distinct rearrangement of chars, built recursively. Reference for small inputs only."""
    if len(chars) <= 1:
        return {chars}
    out: set[str] = set()
    for i, ch in enumerate(chars):
        for rest in arrangements(chars[:i] + chars[i + 1:]):
            out.add(ch + rest)
    return out


def has_permutation_brute(pattern: str, text: str) -> bool:
    return any(p in text for p in arrangements(pattern))


if __name__ == "__main__":
    assert has_permutation("aab", "cabaz") is True
    assert has_permutation("abc", "abxcxb") is False
    assert has_permutation("abc", "") is False
    assert has_permutation("abc", "ab") is False
    assert has_permutation("a", "a") is True
    assert has_permutation("ab", "aab") is True
    assert has_permutation("aab", "ab") is False
    assert has_permutation("aab", "abab") is True
    assert has_permutation("Ab", "ba") is False
    assert has_permutation("abc", "xxcabxx") is True

    rng = random.Random(10)
    for _ in range(500):
        pattern = "".join(rng.choice("abc") for _ in range(rng.randint(1, 5)))
        text = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 10)))
        assert has_permutation(pattern, text) == has_permutation_brute(pattern, text)
    print("ok")
