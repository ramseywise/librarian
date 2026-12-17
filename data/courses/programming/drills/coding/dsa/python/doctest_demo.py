"""A small module whose docstrings double as tests; run it to check them."""
import doctest


def clamp(value: int, low: int, high: int) -> int:
    """Return value limited to the range low..high.

    >>> clamp(5, 0, 10)
    5
    >>> clamp(-3, 0, 10)
    0
    >>> clamp(99, 0, 10)
    10
    """
    return max(low, min(value, high))


def first_repeat(items: list[str]) -> str | None:
    """Return the first item that has already appeared, or None.

    >>> first_repeat(["a", "b", "a", "b"])
    'a'
    >>> first_repeat(["a", "b"]) is None
    True
    >>> first_repeat([])
    """
    seen: set[str] = set()
    for item in items:
        if item in seen:
            return item
        seen.add(item)
    return None


def split_ints(text: str) -> list[int]:
    """Parse a comma separated string of integers.

    >>> split_ints("3, 4,5")
    [3, 4, 5]
    >>> split_ints("")
    []
    >>> split_ints("1,x")
    Traceback (most recent call last):
        ...
    ValueError: invalid literal for int() with base 10: 'x'
    """
    return [int(part) for part in text.split(",") if part.strip()]


if __name__ == "__main__":
    result = doctest.testmod()
    assert result.failed == 0 and result.attempted == 9
    print("ok")
