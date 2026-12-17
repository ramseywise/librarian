"""Raise a float to an integer power by repeated squaring, with O(log |exponent|) recursion depth."""
from __future__ import annotations

import math
import random


def power(base: float, exponent: int) -> float:
    if exponent < 0:
        # Invert once here; the recursion below only sees non-negative exponents.
        return 1.0 / _power(base, -exponent)
    return _power(base, exponent)


def _power(base: float, exponent: int) -> float:
    if exponent == 0:
        return 1.0
    half = _power(base, exponent // 2)  # computed once; calling it twice would make the cost linear
    if exponent % 2 == 0:
        return half * half
    return base * half * half


if __name__ == "__main__":
    assert power(2.0, 10) == 1024.0
    assert power(2.0, -3) == 0.125
    assert power(5.0, 0) == 1.0
    assert power(0.0, 0) == 1.0
    assert power(0.0, 5) == 0.0
    assert power(-2.0, 3) == -8.0
    assert power(-2.0, 4) == 16.0
    assert power(1.0, 2 ** 40) == 1.0
    assert power(-1.0, 2 ** 40 + 1) == -1.0
    assert power(2.0, 40) == float(2 ** 40)
    assert power(3.0, -2) == 1.0 / 9.0
    try:
        power(0.0, -1)
    except ZeroDivisionError:
        pass
    else:
        raise AssertionError("expected ZeroDivisionError")

    rng = random.Random(11)
    for _ in range(500):
        base = rng.randint(-5, 5)
        exp = rng.randint(0, 12)
        assert power(float(base), exp) == float(base ** exp)
        fbase = rng.uniform(0.5, 2.0)
        fexp = rng.randint(-20, 20)
        assert math.isclose(power(fbase, fexp), fbase ** fexp, rel_tol=1e-9)
    print("ok")
