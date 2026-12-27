"""List every balanced bracket string made of n pairs, in lexicographic order with "(" before ")"."""

import itertools


def balanced_brackets(n: int) -> list[str]:
    results: list[str] = []
    path: list[str] = []

    def extend(opened: int, closed: int) -> None:
        if closed == n:
            # closed <= opened <= n, so every bracket has been placed
            results.append("".join(path))
            return
        if opened < n:
            path.append("(")
            extend(opened + 1, closed)
            path.pop()
        # a ")" is only legal while some "(" is still unmatched
        if closed < opened:
            path.append(")")
            extend(opened, closed + 1)
            path.pop()

    extend(0, 0)
    return results


def _is_balanced(text: str) -> bool:
    depth = 0
    for ch in text:
        depth += 1 if ch == "(" else -1
        if depth < 0:
            return False
    return depth == 0


if __name__ == "__main__":
    assert balanced_brackets(0) == [""]
    assert balanced_brackets(1) == ["()"]
    assert balanced_brackets(2) == ["(())", "()()"]
    assert balanced_brackets(3) == ["((()))", "(()())", "(())()", "()(())", "()()()"]
    for size in range(0, 7):
        brute = ["".join(p) for p in itertools.product("()", repeat=2 * size) if _is_balanced("".join(p))]
        assert balanced_brackets(size) == brute, size
    assert len(balanced_brackets(8)) == 1430
    print("ok")
