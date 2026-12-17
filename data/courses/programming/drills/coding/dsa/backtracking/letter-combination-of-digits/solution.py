"""Expand a string of keypad digits into every letter combination, given a digit-to-letters keymap."""

import itertools
import random


def expand(digits: str, keymap: dict[str, str]) -> list[str]:
    if not digits:
        return []
    results: list[str] = []
    path: list[str] = []

    def extend(pos: int) -> None:
        if pos == len(digits):
            results.append("".join(path))
            return
        for letter in keymap[digits[pos]]:
            path.append(letter)
            extend(pos + 1)
            path.pop()

    extend(0)
    return results


if __name__ == "__main__":
    small = {"2": "ab", "3": "cd", "4": "e"}
    assert expand("23", small) == ["ac", "ad", "bc", "bd"]
    assert expand("342", small) == ["cea", "ceb", "dea", "deb"]
    assert expand("4", small) == ["e"]
    assert expand("", small) == []
    assert expand("22", small) == ["aa", "ab", "ba", "bb"]
    rng = random.Random(7)
    for _ in range(200):
        keymap = {str(d): "".join(rng.sample("abcdefgh", rng.randint(1, 4))) for d in range(2, 6)}
        digits = "".join(rng.choice("2345") for _ in range(rng.randint(1, 5)))
        brute = ["".join(p) for p in itertools.product(*(keymap[d] for d in digits))]
        assert expand(digits, keymap) == brute
    print("ok")
