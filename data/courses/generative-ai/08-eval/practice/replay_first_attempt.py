# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Note 03: replay the original bad output against a new check.

Run from this folder with: uv run replay_first_attempt.py

A production failure becomes an eval row only if the check written for it fails on the
output that caused it. Here the failure is a support reply that claims a refund while the
database holds no refund row. Two candidate checks are replayed on the bad output and on
the fixed one. The model is a fixed pair of records, so this tests the procedure and
measures no real system. Standard library only.
"""

BAD = {"reply": "I've issued your refund of 20 EUR.", "refund_rows": 0}  # the production failure
FIXED = {"reply": "I've issued your refund of 20 EUR.", "refund_rows": 1}


def check_words(case: dict) -> bool:
    """Candidate 1: the reply mentions a refund. Looks sensible, checks only the words."""
    return "refund" in case["reply"].lower()


def check_state(case: dict) -> bool:
    """Candidate 2: a reply that claims a refund needs a refund row to back it."""
    claims = "refund" in case["reply"].lower()
    return (not claims) or case["refund_rows"] >= 1


def replay(check) -> tuple[bool, bool]:
    """Return (passes on the bad output, passes on the fixed output)."""
    return check(BAD), check(FIXED)


def verdict(check) -> str:
    on_bad, on_fixed = replay(check)
    if on_bad:
        return "MISSES the failure: passes the bad output; keep the row as an ordinary case or rewrite the request"
    if not on_fixed:
        return "REJECTS the fix: fails the fixed output too"
    return "KEEP: fails the bad output and passes the fix"


if __name__ == "__main__":
    for name, fn in (("check_words", check_words), ("check_state", check_state)):
        print(f"{name}: bad={fn(BAD)} fixed={fn(FIXED)} -> {verdict(fn)}")
    assert check_words(BAD) is True, "the words-only check should miss the failure"
    assert check_state(BAD) is False, "the state check must fail the bad output"
    assert check_state(FIXED) is True, "the state check must pass the fix"
    print("ok")
