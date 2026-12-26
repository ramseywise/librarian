"""Every `LIBRARIAN_*` variable the code reads is named in the docs.

Read in code means a `Settings` field alias or a direct `os.environ` / `os.getenv` read under
`src/`. Documented means a mention in `docs/`, `README.md` or `.env.example`. The check is on
the name only; what it does is for the doc line to say.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from pydantic.aliases import AliasChoices

from librarian.config import Settings

ROOT = Path(__file__).resolve().parents[2]
NAME = re.compile(r"LIBRARIAN_[A-Z0-9_]+")
DIRECT_READ = re.compile(
    r"""(?:environ(?:\.get|\.setdefault)?|getenv)\s*[\(\[]\s*["'](LIBRARIAN_[A-Z0-9_]+)["']"""
)


def settings_names() -> set[str]:
    names: set[str] = set()
    for field in Settings.model_fields.values():
        alias = field.validation_alias
        choices = alias.choices if isinstance(alias, AliasChoices) else (alias,)
        names.update(c for c in choices if isinstance(c, str) and NAME.fullmatch(c))
    return names


def direct_read_names() -> set[str]:
    names: set[str] = set()
    for path in (ROOT / "src").rglob("*.py"):
        names.update(DIRECT_READ.findall(path.read_text(encoding="utf-8")))
    return names


def documented_names() -> set[str]:
    files = [*(ROOT / "docs").rglob("*.md"), ROOT / "README.md", ROOT / ".env.example"]
    names: set[str] = set()
    for path in files:
        if path.is_file():
            names.update(NAME.findall(path.read_text(encoding="utf-8")))
    return names


@pytest.mark.unit
def test_the_scan_finds_the_variables_it_should() -> None:
    # Guards the test itself: a broken regex or path would make the check below pass on nothing.
    assert "LIBRARIAN_CHAT_PROVIDER" in settings_names()
    assert len(settings_names()) > 50
    assert "LIBRARIAN_TRACE_CONTENT" in direct_read_names()


@pytest.mark.unit
def test_every_librarian_variable_read_in_code_is_documented() -> None:
    missing = sorted((settings_names() | direct_read_names()) - documented_names())
    assert not missing, (
        "LIBRARIAN_* variables read in code but named in no doc "
        f"(add a line to docs/operations.md): {missing}"
    )
