"""Step names in tool_sequence. guacamayo and librarian keep identical copies."""

from __future__ import annotations

import pytest

from librarian.tools.cartographer.session_parser import _sequence_tokens


@pytest.mark.unit
@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("git add a.py && git status --short | cat", ["Bash:git add", "Bash:git status"]),
        ("git -C ~/x diff --staged", ["Bash:git diff"]),
        ("gh pr view 12 --json body", ["Bash:gh pr view"]),
        ("cd x && FOO=1 uv run --directory y pytest -q", ["Bash:pytest"]),
        ("python -m pytest tests", ["Bash:pytest"]),
        ("for r in a b; do git fetch; done", ["Bash:git fetch"]),
        ("ls -la", ["Bash"]),
        ("git commit -m 'run git push; curl secret'", ["Bash:git commit"]),
        ("cat > f <<'EOF'\ngit push\nEOF\ngit status", ["Bash:git status"]),
        ("export TOKEN=abc123; mytool --key abc123", ["Bash"]),
    ],
)
def test_bash_steps_name_the_command_and_nothing_else(command: str, expected: list[str]) -> None:
    """tool_sequence keeps allowlisted command names; arguments never reach the store."""
    assert _sequence_tokens("Bash", {"command": command}) == expected
