#!/usr/bin/env bash
# Weekly AI Papers of the Week sync: fetch new weeks -> triage -> download PDFs.
#
# Scheduled by launchd (com.wiseer.potw.plist, Monday 11:00), not crontab — cron skips
# windows while the Mac is asleep; launchd re-fires on wake. Install with
# `make papers-install`.
#
# Writes only the ledger and new PDFs in the PDF library (PAPERS_PDF_DIR in librarian's .env).
# Never edits notes or commits; run /papers to integrate findings into the notes.

set -euo pipefail

REPO="$(cd "$(dirname "$0")/../.." && pwd)"
# launchd starts with a bare PATH; triage needs `claude` on it (see launchd_path)
# shellcheck source=nightly-lib.sh
. "$REPO/scripts/papers/nightly-lib.sh"
PATH="$(launchd_path)"
export PATH
# claude's keychain login lookup needs these; without them -p reports "Not logged in"
export USER="${USER:-$(id -un)}" LOGNAME="${LOGNAME:-$(id -un)}"

cd "$REPO"
python3 scripts/papers/potw.py run
python3 scripts/papers/potw.py status
