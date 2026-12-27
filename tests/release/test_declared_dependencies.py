"""Every third-party module imported at module level in src/librarian is declared in pyproject.toml,
as a base dependency or in a named extra. A transitive install is not a declaration: PyYAML was
imported for a long while with nothing naming it outside the presenter extra."""

from __future__ import annotations

import ast
import re
import sys
import tomllib
from importlib.metadata import packages_distributions
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src" / "librarian"

# Import name -> distribution, for modules whose extra is not installed in every environment
# (packages_distributions() only sees what is installed) or whose installed dist is a split-out part.
IMPORT_TO_DIST = {"pptx": "python-pptx", "pipecat": "pipecat-ai", "fastmcp": "fastmcp"}

# top-level import name -> reason it is not declared by name. Add an entry only with a reason.
ALLOWLIST: dict[str, str] = {
    "kokoro_onnx": "installed by the pipecat-ai[kokoro] extra of the voice extra, pinned there",
}


def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _requirement_name(req: str) -> str:
    return _norm(re.split(r"[\s\[<>=!~;@(]", req.strip(), maxsplit=1)[0])


def _declared() -> set[str]:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    reqs = list(project.get("dependencies", []))
    for extra in project.get("optional-dependencies", {}).values():
        reqs.extend(extra)
    return {_requirement_name(r) for r in reqs}


def _module_level_imports(tree: ast.Module) -> set[str]:
    found: set[str] = set()

    def visit(node: ast.AST) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.FunctionDef | ast.AsyncFunctionDef):
                continue
            if isinstance(child, ast.If) and "TYPE_CHECKING" in ast.unparse(child.test):
                continue
            if isinstance(child, ast.Import):
                found.update(a.name.split(".")[0] for a in child.names)
            elif isinstance(child, ast.ImportFrom) and child.level == 0 and child.module:
                found.add(child.module.split(".")[0])
            visit(child)

    visit(tree)
    return found


def _third_party_imports() -> dict[str, str]:
    """Top-level import name -> one file that imports it."""
    out: dict[str, str] = {}
    for path in sorted(SRC.rglob("*.py")):
        for name in _module_level_imports(ast.parse(path.read_text())):
            if name in sys.stdlib_module_names or name in {"librarian", "__future__"}:
                continue
            out.setdefault(name, str(path.relative_to(ROOT)))
    return out


def test_module_level_third_party_imports_are_declared() -> None:
    declared = _declared()
    dists = packages_distributions()
    missing = []
    for name, where in _third_party_imports().items():
        if name in ALLOWLIST:
            continue
        if name in IMPORT_TO_DIST:
            owners = {_norm(IMPORT_TO_DIST[name])}
        else:
            owners = {_norm(d) for d in dists.get(name, [])} or {_norm(name)}
        if not owners & declared:
            missing.append(f"{name} (dist {sorted(owners)}), first seen in {where}")
    assert not missing, "imported but not declared in pyproject.toml:\n" + "\n".join(missing)
