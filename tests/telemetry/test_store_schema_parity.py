"""librarian and guacamayo write one sessions.db with INSERT OR REPLACE.

A column only one of them knows is blanked when the other rewrites the row, and a primary
key only one of them knows turns every re-run into duplicates (3,287 duplicate findings by
2026-12-17). The two modules are separate copies, so this is what keeps them in step.
Skipped where guacamayo is not cloned, so CI does not cover it.
"""

from __future__ import annotations

import ast
import os
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parents[2] / "src/librarian/tools/cartographer/factstore.py"
_THERE = (
    Path(os.environ.get("GUACAMAYO_DIR", Path.home() / "workspace/guacamayo"))
    / "src/telemetry/factstore.py"
)


def _table(path: Path, name: str) -> dict[str, str]:
    """Read a module-level dict literal without importing the other repo."""
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if (
            isinstance(node, ast.AnnAssign)
            and isinstance(node.target, ast.Name)
            and node.target.id == name
            and isinstance(node.value, ast.Dict)
        ):
            return {
                ast.unparse(k): ast.unparse(v)
                for k, v in zip(node.value.keys, node.value.values, strict=True)
                if k is not None
            }
    raise AssertionError(f"{name} not found in {path}")


@pytest.mark.skipif(not _THERE.exists(), reason="guacamayo is not cloned here")
@pytest.mark.parametrize(
    "name",
    [
        "FACT_COLUMNS",
        "NULLABLE_COLUMNS",
        "FINDING_COLUMNS",
        "EXPERIMENT_VERDICT_COLUMNS",
        "_ERROR_KIND_CATEGORY",
    ],
)
def test_shared_store_tables_match_guacamayo(name: str) -> None:
    assert _table(_HERE, name) == _table(_THERE, name)
