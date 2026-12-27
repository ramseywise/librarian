#!/usr/bin/env bash
# SessionStart hook: warn when the session handover is older than HEAD.
# Fails open: any error is swallowed and the exit code is always 0.
# Keep-or-remove: after a week of logs/handover-hook.log, keep only if >= 1 in 5 sessions warned.

ROOT="${CLAUDE_PROJECT_DIR:-$(pwd)}"
SCRIPT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/scripts/handover_state.py"
if [[ -f "$SCRIPT" ]]; then
  python3 "$SCRIPT" --check --repo "$ROOT" 2>/dev/null || echo "handover check skipped"
fi
exit 0
