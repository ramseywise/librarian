"""The repo's Claude settings carry their own deny list, so a clone, a cloud session or an
unattended run is bounded without anyone's global config, and no deploy or install target runs
without a prompt."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SETTINGS = ROOT / ".claude" / "settings.json"
NIGHTLY = ROOT / "scripts" / "papers" / "papers-nightly.sh"
REQUIRED_DENY = [
    "Bash(git commit:*)",
    "Bash(git push:*)",
    "Bash(gh pr create:*)",
    "Bash(gh pr merge:*)",
    "Bash(sudo:*)",
    "Bash(rm -rf:*)",
]
PROMPTED_TARGETS = ["deploy-content", "papers-nightly-install", "papers-install", "app-build"]


def _permissions() -> dict:
    return json.loads(SETTINGS.read_text())["permissions"]


def test_settings_deny_the_irreversible_commands() -> None:
    deny = _permissions().get("deny") or []
    assert [rule for rule in REQUIRED_DENY if rule not in deny] == []


def test_make_is_allowed_by_target_not_wholesale() -> None:
    allow = _permissions()["allow"]
    assert "Bash(make:*)" not in allow
    for target in PROMPTED_TARGETS:
        command = f"make {target}"
        admitted = [
            rule
            for rule in allow
            if (m := re.fullmatch(r"Bash\((.*):\*\)", rule)) and command.startswith(m.group(1))
        ]
        assert admitted == [], (target, admitted)


def test_every_nightly_session_carries_the_deny_list() -> None:
    text = NIGHTLY.read_text()
    deny_line = next(line for line in text.splitlines() if line.startswith("SESSION_DENY="))
    for rule in ["Bash(git commit:*)", "Bash(git push:*)", "Bash(sudo:*)", "Bash(rm -rf:*)"]:
        assert f'"{rule}"' in deny_line
    assert '"${WIKI_DENY[@]}"' in deny_line
    assert '--disallowedTools "${SESSION_DENY[@]}"' in text
