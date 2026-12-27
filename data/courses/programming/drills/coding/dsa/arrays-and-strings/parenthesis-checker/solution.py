"""Check that (), [] and {} are balanced and properly nested, ignoring other characters, with a stack."""
import random

PAIRS = {")": "(", "]": "[", "}": "{"}


def is_balanced(text: str) -> bool:
    stack: list[str] = []
    for char in text:
        if char in PAIRS.values():
            stack.append(char)
        elif char in PAIRS:
            # The most recent unclosed opener is the only one this closer may match.
            if not stack or stack.pop() != PAIRS[char]:
                return False
    return not stack


def brute_force(text: str) -> bool:
    # Repeatedly delete adjacent matched pairs; balanced text shrinks to nothing.
    brackets = "".join(c for c in text if c in "()[]{}")
    previous = None
    while previous != brackets:
        previous = brackets
        for pair in ("()", "[]", "{}"):
            brackets = brackets.replace(pair, "")
    return brackets == ""


if __name__ == "__main__":
    assert is_balanced("{a[b(c)]d}")
    assert not is_balanced("([)]")
    assert is_balanced("")
    assert is_balanced("no brackets at all")
    assert not is_balanced("((")
    assert not is_balanced("))")
    assert not is_balanced("(]")
    assert is_balanced("()[]{}")
    assert not is_balanced("{[}")
    rng = random.Random(4)
    for _ in range(1000):
        s = "".join(rng.choice("()[]{}x") for _ in range(rng.randint(0, 10)))
        assert is_balanced(s) == brute_force(s), s
    print("ok")
