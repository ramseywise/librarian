"""Shortest substring that covers a multiset of characters, using a grow-then-shrink two-pointer window."""
from __future__ import annotations

import random
from collections import Counter


def shortest_cover(text: str, need: str) -> str:
    if not need or not text:
        return ""
    lacking = Counter(need)  # how many of each character the window still lacks; negative means surplus
    missing = len(need)
    best_start, best_len = 0, len(text) + 1
    left = 0
    for right, ch in enumerate(text):
        if lacking[ch] > 0:
            missing -= 1
        lacking[ch] -= 1
        while missing == 0:
            # Strict < keeps the leftmost window when two have the same length.
            if right - left + 1 < best_len:
                best_start, best_len = left, right - left + 1
            dropped = text[left]
            lacking[dropped] += 1
            if lacking[dropped] > 0:
                missing += 1
            left += 1
    return "" if best_len > len(text) else text[best_start:best_start + best_len]


def shortest_cover_brute(text: str, need: str) -> str:
    if not need:
        return ""
    want = Counter(need)
    best = ""
    for i in range(len(text)):
        for j in range(i + 1, len(text) + 1):
            if not (want - Counter(text[i:j])) and (not best or j - i < len(best)):
                best = text[i:j]
    return best


if __name__ == "__main__":
    assert shortest_cover("ttgcatgacgt", "tag") == "atg"
    assert shortest_cover("ttgcatgacgt", "gg") == "gacg"
    assert shortest_cover("abc", "d") == ""
    assert shortest_cover("", "a") == ""
    assert shortest_cover("abc", "") == ""
    assert shortest_cover("a", "aa") == ""
    assert shortest_cover("aa", "aa") == "aa"
    assert shortest_cover("xbyxbz", "xz") == "xbz"
    assert shortest_cover("Ab", "a") == ""

    rng = random.Random(14)
    for _ in range(500):
        text = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 12)))
        need = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 4)))
        assert shortest_cover(text, need) == shortest_cover_brute(text, need), (text, need)
    print("ok")
