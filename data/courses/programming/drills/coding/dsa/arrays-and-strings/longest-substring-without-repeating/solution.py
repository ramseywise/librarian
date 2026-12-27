"""Length of the longest run of distinct characters, using a sliding window and a last-seen index per character."""

import random


def longest_distinct_run(s: str) -> int:
    last: dict[str, int] = {}
    left = 0
    best = 0
    for right, ch in enumerate(s):
        # Only move left forward: a stale entry from before the window must not pull it back.
        if ch in last and last[ch] >= left:
            left = last[ch] + 1
        last[ch] = right
        best = max(best, right - left + 1)
    return best


def longest_distinct_run_brute(s: str) -> int:
    best = 0
    for i in range(len(s)):
        for j in range(i, len(s)):
            part = s[i : j + 1]
            if len(set(part)) == len(part):
                best = max(best, len(part))
    return best


if __name__ == "__main__":
    assert longest_distinct_run("rotorcraft") == 5
    assert longest_distinct_run("") == 0
    assert longest_distinct_run("z") == 1
    assert longest_distinct_run("aaaa") == 1
    assert longest_distinct_run("abcdef") == 6
    assert longest_distinct_run("abba") == 2
    assert longest_distinct_run("a b a") == 3
    rng = random.Random(9)
    for _ in range(500):
        text = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 12)))
        assert longest_distinct_run(text) == longest_distinct_run_brute(text), text
    print("ok")
