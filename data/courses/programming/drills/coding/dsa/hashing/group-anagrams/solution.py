"""Group words that are anagrams of each other by hashing their sorted letters, O(n * k log k) time."""
import random
from collections import defaultdict


def group_anagrams(words: list[str]) -> list[list[str]]:
    groups: dict[str, list[str]] = defaultdict(list)
    for word in words:
        # Anagrams share the same sorted letters, so that string is a canonical key.
        groups["".join(sorted(word))].append(word)
    # Dicts keep insertion order, so groups come out in order of first appearance.
    return list(groups.values())


def brute_force(words: list[str]) -> list[list[str]]:
    result: list[list[str]] = []
    for word in words:
        for group in result:
            if sorted(group[0]) == sorted(word):
                group.append(word)
                break
        else:
            result.append([word])
    return result


if __name__ == "__main__":
    out = group_anagrams(["tone", "note", "bat", "eton", "tab", "zip"])
    assert out == [["tone", "note", "eton"], ["bat", "tab"], ["zip"]]
    assert group_anagrams([]) == []
    assert group_anagrams([""]) == [[""]]
    assert group_anagrams(["", ""]) == [["", ""]]
    assert group_anagrams(["aab", "aba", "abb"]) == [["aab", "aba"], ["abb"]]
    assert group_anagrams(["a", "a"]) == [["a", "a"]]
    rng = random.Random(9)
    for _ in range(500):
        data = ["".join(rng.choice("abc") for _ in range(rng.randint(0, 4))) for _ in range(rng.randint(0, 10))]
        assert group_anagrams(data) == brute_force(data), data
    print("ok")
