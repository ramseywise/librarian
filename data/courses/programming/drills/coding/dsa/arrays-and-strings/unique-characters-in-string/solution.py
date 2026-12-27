"""Check whether every character of a string is different, using a set with early exit, O(n) time."""
import random


def all_unique(text: str) -> bool:
    seen: set[str] = set()
    for char in text:
        if char in seen:
            return False
        seen.add(char)
    return True


def brute_force(text: str) -> bool:
    return all(text[i] != text[j] for i in range(len(text)) for j in range(i + 1, len(text)))


if __name__ == "__main__":
    assert all_unique("kiosk") is False
    assert all_unique("planet")
    assert all_unique("")
    assert all_unique("a")
    assert not all_unique("aa")
    assert all_unique("aA")
    assert all_unique("a b")
    assert not all_unique("a  b")
    rng = random.Random(8)
    for _ in range(500):
        s = "".join(rng.choice("abcdefgh") for _ in range(rng.randint(0, 9)))
        assert all_unique(s) == brute_force(s), s
    print("ok")
