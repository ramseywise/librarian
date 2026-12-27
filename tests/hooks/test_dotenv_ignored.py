"""Every stack's env file is ignored and blocked from a commit; the templates are not.
`./librarian --stack <name>` reads `.env.<name>`, and this repo is public."""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SECRETS = [".env", ".env.local", ".env.staging", ".env.prod", ".env.demo2"]
TEMPLATES = [".env.example", ".env.staging.example", ".env.prod.example"]


def _ignored(name: str) -> bool:
    out = subprocess.run(["git", "check-ignore", "-q", "--no-index", name], cwd=ROOT, check=False)
    return out.returncode == 0


@pytest.mark.skipif(shutil.which("git") is None, reason="needs git")
def test_every_stack_env_file_is_ignored_and_templates_are_not() -> None:
    assert [n for n in SECRETS if not _ignored(n)] == []
    assert [n for n in TEMPLATES if _ignored(n)] == []


def test_the_pre_commit_hook_blocks_every_stack_env_file() -> None:
    config = yaml.safe_load((ROOT / ".pre-commit-config.yaml").read_text())
    hook = next(h for r in config["repos"] for h in r["hooks"] if h["id"] == "no-dotenv-staged")
    files, exclude = re.compile(hook["files"]), re.compile(hook.get("exclude", "(?!)"))

    def blocked(name: str) -> bool:
        return bool(files.search(name)) and not exclude.search(name)

    assert [n for n in SECRETS if not blocked(n)] == []
    assert [n for n in TEMPLATES if blocked(n)] == []
