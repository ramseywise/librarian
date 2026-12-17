"""Run-length encode a list of characters in place and return the new length, O(n) time, O(1) extra space."""
import random
from itertools import groupby


def compress(chars: list[str]) -> int:
    write = 0
    read = 0
    while read < len(chars):
        start = read
        while read < len(chars) and chars[read] == chars[start]:
            read += 1
        chars[write] = chars[start]
        write += 1
        run = read - start
        if run > 1:
            # write never passes read, so the digits cannot overwrite characters not yet scanned.
            for digit in str(run):
                chars[write] = digit
                write += 1
    return write


def brute_force(chars: list[str]) -> list[str]:
    out: list[str] = []
    for char, group in groupby(chars):
        count = len(list(group))
        out.append(char)
        if count > 1:
            out.extend(str(count))
    return out


if __name__ == "__main__":
    tape = list("aabccc")
    size = compress(tape)
    assert size == 5 and tape[:size] == ["a", "2", "b", "c", "3"]
    tape = ["x"] * 12
    size = compress(tape)
    assert size == 3 and tape[:size] == ["x", "1", "2"]
    tape = ["q"]
    assert compress(tape) == 1 and tape == ["q"]
    tape = list("abc")
    assert compress(tape) == 3 and tape == list("abc")
    assert compress([]) == 0
    rng = random.Random(6)
    for _ in range(500):
        tape = [rng.choice("abc") for _ in range(rng.randint(0, 30))]
        expected = brute_force(tape)
        size = compress(tape)
        assert tape[:size] == expected
    tape = ["z"] * 100 + ["y"]
    size = compress(tape)
    assert tape[:size] == ["z", "1", "0", "0", "y"]
    print("ok")
