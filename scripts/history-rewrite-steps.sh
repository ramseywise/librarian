#!/usr/bin/env bash
# history-rewrite-steps.sh: replace `main` with one clean root commit (issue #274, phase 3 of
# .claude/docs/plans/2026-12-17-public-release.md). Read it all before you run any step.
#
# WHAT IT DOES
#   backup        bundle of every branch and tag, branch-protection JSON, stale-SHA list
#   orphan        tag the old main `before-reset`, make an orphan branch `clean-main`, one commit
#   verify        tree identical to the old main, nothing private tracked, gitleaks clean
#   push          force-push clean-main to origin/main (needs I_HAVE_A_VERIFIED_BACKUP=1)
#   prune-remote  delete the other remote branches and the preserve tag (same variable)
#   check-clone   fresh clone: one commit on main, and no saved SHA still quoted in the tree
#   support-request  PRINTS the GitHub Support request text for the pull-request refs (no network)
#
# WHAT IT DOES NOT REMOVE
#   * About 161 `refs/pull/N/head` refs on GitHub still point at the old commits, and anyone
#     holding an old SHA can open it. Only GitHub Support can delete those refs (step 6 of the plan;
#     the checklist is printed after `push`).
#   * Clones that already exist, and anything cached elsewhere.
#   * Pushing ANY old branch (or the old tag, or a stale worktree) brings the old history back.
#
# It runs nothing unless you name a step. Each step prints its commands and waits for a typed
# confirmation before it changes a ref. Nothing here is undone by a second run: read, then go.
#
# USAGE
#   scripts/history-rewrite-steps.sh                       # this help, changes nothing
#   scripts/history-rewrite-steps.sh backup [DIR]          # DIR, else $LIBRARIAN_BACKUP_DIR, else $HOME
#   scripts/history-rewrite-steps.sh orphan [DIR]
#   scripts/history-rewrite-steps.sh verify
#   I_HAVE_A_VERIFIED_BACKUP=1 scripts/history-rewrite-steps.sh push
#   I_HAVE_A_VERIFIED_BACKUP=1 scripts/history-rewrite-steps.sh prune-remote
#   scripts/history-rewrite-steps.sh check-clone [DIR]
#   scripts/history-rewrite-steps.sh support-request       # prints text to paste; sends nothing
set -euo pipefail

PRESERVE_TAG="preserve/worktree-2026-09-01"
BUNDLE_NAME="librarian-full-backup.bundle"
PROTECTION_NAME="librarian-protection.json"
SHAS_NAME="librarian-stale-shas.json"

usage() {
  sed -n '2,/^set -euo/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'
}

die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }

# Print a command, then run it.
run() { printf '+ %s\n' "$(printf '%q ' "$@")"; "$@"; }

confirm() { # confirm WORD: the user must type WORD
  local answer
  printf 'Type "%s" to continue, anything else aborts: ' "$1"
  read -r answer
  [ "$answer" = "$1" ] || die "aborted"
}

need_backup_var() {
  [ "${I_HAVE_A_VERIFIED_BACKUP:-}" = "1" ] \
    || die "set I_HAVE_A_VERIFIED_BACKUP=1 once you have checked the bundle (step 'backup')"
}

repo_slug() { # owner/name from the origin URL, any of the usual forms
  local url
  url="$(git remote get-url origin)"
  url="${url%.git}"
  case "$url" in
    git@*:*) printf '%s\n' "${url#*:}" ;;
    ssh://*|https://*|http://*) printf '%s\n' "$url" | sed -E 's#^[a-z+]+://([^@/]+@)?[^/]+/##' ;;
    *) die "cannot read a GitHub slug from origin: $url" ;;
  esac
}

backup_dir() { printf '%s\n' "${1:-${LIBRARIAN_BACKUP_DIR:-$HOME}}"; }

check_py() { # run the stale-SHA checker with uv, else plain python3
  if command -v uv >/dev/null 2>&1; then
    uv run --no-project python scripts/check_stale_shas.py "$@"
  else
    python3 scripts/check_stale_shas.py "$@"
  fi
}

require_clean_tree() {
  [ -z "$(git status --porcelain --untracked-files=no)" ] \
    || die "git status is not clean (commit or stash the finished work first)"
  if [ -n "$(git status --porcelain --untracked-files=normal | grep '^??' || true)" ]; then
    printf 'note: untracked files exist; they will not be in the new commit\n'
  fi
}

step_backup() {
  local dir slug
  dir="$(backup_dir "${1:-}")"
  [ -d "$dir" ] || die "backup directory does not exist: $dir"
  slug="$(repo_slug)"
  printf 'Backup into %s (private: the bundle holds all the history being removed)\n' "$dir"
  printf 'Commands:\n  git fetch origin\n  git bundle create %s/%s --all\n  git bundle verify ...\n' "$dir" "$BUNDLE_NAME"
  printf '  gh api repos/%s/branches/main/protection > %s/%s\n' "$slug" "$dir" "$PROTECTION_NAME"
  printf '  scripts/check_stale_shas.py --save %s/%s\n' "$dir" "$SHAS_NAME"
  confirm backup
  umask 077
  run git fetch origin
  run git bundle create "$dir/$BUNDLE_NAME" --all
  run git bundle verify "$dir/$BUNDLE_NAME"
  printf '+ gh api repos/%s/branches/main/protection > %s/%s\n' "$slug" "$dir" "$PROTECTION_NAME"
  gh api "repos/$slug/branches/main/protection" > "$dir/$PROTECTION_NAME"
  # Exit 1 means "found SHAs", which is the expected result here.
  printf '+ check_stale_shas.py --save %s/%s\n' "$dir" "$SHAS_NAME"
  check_py --save "$dir/$SHAS_NAME" || [ $? -eq 1 ] || die "stale-SHA checker failed"
  cat <<EOF

Backup done. Before 'orphan':
  [ ] Phases 1 and 2 are committed on main (the rewritten course groups), or the old text goes into
      the first commit.
  [ ] Copy $dir/$BUNDLE_NAME somewhere you trust, and test that you can read it.
EOF
}

step_orphan() {
  local dir bundle shas branch
  dir="$(backup_dir "${1:-}")"
  bundle="$dir/$BUNDLE_NAME"
  shas="$dir/$SHAS_NAME"
  [ -f "$bundle" ] || die "no bundle at $bundle (run 'backup' first)"
  git bundle verify "$bundle" >/dev/null 2>&1 || die "git bundle verify failed for $bundle"
  [ -s "$shas" ] || die "stale-SHA list missing: $shas (run 'backup', which saves it)"
  branch="$(git rev-parse --abbrev-ref HEAD)"
  [ "$branch" = "main" ] || die "check out main first (on '$branch')"
  require_clean_tree
  git fetch origin >/dev/null
  [ "$(git rev-parse main)" = "$(git rev-parse origin/main)" ] || die "main differs from origin/main"
  git rev-parse -q --verify refs/tags/before-reset >/dev/null && die "tag before-reset already exists"
  git rev-parse -q --verify refs/heads/clean-main >/dev/null && die "branch clean-main already exists"
  printf 'Preconditions hold. Commands:\n'
  printf '  git tag before-reset main          # local only, never push it\n'
  printf '  git checkout --orphan clean-main\n'
  printf '  git commit -m "Initial public release"\n'
  confirm orphan
  run git tag before-reset main
  run git checkout --orphan clean-main
  run git commit -m "Initial public release"
  printf '\nNext: scripts/history-rewrite-steps.sh verify\n'
}

step_verify() {
  local diff leaked
  [ "$(git rev-parse --abbrev-ref HEAD)" = "clean-main" ] || die "check out clean-main first"
  git rev-parse -q --verify refs/tags/before-reset >/dev/null || die "tag before-reset is missing"
  [ "$(git rev-list --count clean-main)" = "1" ] || die "clean-main is not a single commit"
  printf '+ git diff --stat before-reset clean-main\n'
  diff="$(git diff --stat before-reset clean-main)"
  [ -z "$diff" ] || { printf '%s\n' "$diff"; die "tree differs from the old main"; }
  printf '+ git ls-files | grep -E private/|data/raw/|.env\n'
  leaked="$(git ls-files | grep -E '/private/|^data/raw/|(^|/)\.env$' || true)"
  [ -z "$leaked" ] || { printf '%s\n' "$leaked"; die "tracked files that must not be public"; }
  command -v gitleaks >/dev/null 2>&1 || die "gitleaks not installed (brew install gitleaks)"
  run gitleaks git . --log-opts="clean-main"
  printf 'verify: ok (one commit, identical tree, nothing private tracked, gitleaks clean)\n'
}

step_push() {
  local slug before worktrees
  need_backup_var
  worktrees="$(git worktree list | wc -l | tr -d ' ')"
  slug="$(repo_slug)"
  step_verify
  before="$(git rev-parse before-reset)"
  cat <<EOF

MANUAL, before the push:
  [ ] GitHub > $slug > Settings > Branches > main: turn ON "Allow force pushes".
  [ ] Merge or close every open pull request first (gh pr list): its branch holds old history and
      cannot be merged into the new main. Dependabot opens its own again.
Commands:
  git push --force-with-lease=main:$before origin clean-main:main
  git branch -M clean-main main
  git branch --set-upstream-to=origin/main main
EOF
  confirm force-push
  run git push --force-with-lease="main:$before" origin clean-main:main
  run git branch -M clean-main main
  run git branch --set-upstream-to=origin/main main
  cat <<EOF

MANUAL, after the push:
  [ ] Turn "Allow force pushes" OFF again (Settings > Branches > main).
  [ ] Then: I_HAVE_A_VERIFIED_BACKUP=1 scripts/history-rewrite-steps.sh prune-remote
  [ ] Ask GitHub Support to delete the refs/pull/N/head refs and cached views. Say that old commits
      hold private meeting, session and document captures, and give a few old SHAs (they are in the
      saved stale-SHA list and in the bundle).
  [ ] Local old branches and every other worktree (git worktree list) still hold old history: move unfinished
      work to the new main as a patch, then delete them (git worktree remove, git branch -D).
      Never push an old branch.
  [ ] Replace or drop the commit SHAs quoted in the docs (scripts/check_stale_shas.py lists them).
  [ ] Delete the .gitleaksignore entries for commits the rewrite removed (the checker lists them in
      their own section; path-only entries stay).
  [ ] Run the gitleaks history scan on the rewritten repo (gitleaks git . --log-opts="main") to
      confirm the database password item from plan 1.6 (the old captured doc named in that plan)
      is gone from history.
  [ ] Rotate that password anyway: clones made before the rewrite keep it.
  [ ] Re-clone, or delete, every old clone and worktree: $worktrees worktree(s) listed by
      'git worktree list' (the main checkout counts as one).
  [ ] Support request text: scripts/history-rewrite-steps.sh support-request
EOF
}

step_support_request() { # print only: no network call, nothing sent
  cat <<'EOF'
Paste into https://support.github.com/contact (repository: <owner>/<repo>), after 'push':

Subject: Please remove pull-request refs and cached views for <owner>/<repo> after a history rewrite

Hello,

I replaced the history of <owner>/<repo> with a single root commit on main (force push) and
deleted the other branches and tags. The old commits are still reachable, though, because
refs/pull/<N>/head (about 161 refs) keep pointing at them, and anyone holding an old commit SHA can
still open it through the repository URL or the pull request pages.

The old commits contain captured private material (meeting, session, Notion and Drive notes) that
I removed from the repository and need to be unreachable. Please:
  1. delete the refs/pull/*/head and refs/pull/*/merge refs that point at the old commits;
  2. remove the cached views of those commits and pull request diffs;
  3. run garbage collection on the repository so the unreachable objects are dropped.

A few old commit SHAs (I can send more on request): <old-sha-1> <old-sha-2> <old-sha-3>
There are no forks. The repository stays: stars, issues and settings are unchanged.

Thank you.
EOF
  printf '\n(Fill the placeholders; old SHAs come from the saved stale-SHA list or the bundle.)\n'
}

step_prune_remote() {
  local refs ref
  need_backup_var
  [ "$(git rev-parse --abbrev-ref HEAD)" = "main" ] || die "run this from the new main"
  [ "$(git rev-list --count origin/main 2>/dev/null || echo 0)" = "1" ] \
    || die "origin/main is not a single commit; run 'push' first (git fetch origin to refresh)"
  printf '+ git ls-remote --heads --tags origin\n'
  git ls-remote --heads --tags origin
  refs="$(git ls-remote --heads origin | awk '{print $2}' | grep -v '^refs/heads/main$' || true)"
  printf '\nWill delete the tag refs/tags/%s (if present) and these branches:\n' "$PRESERVE_TAG"
  printf '%s\n' "${refs:-  (none)}"
  printf 'Other remote tags are NOT touched; each one that points at old history keeps it reachable.\n'
  printf 'Check the list above and delete such tags by hand.\n'
  confirm delete-remote
  if git ls-remote --exit-code --tags origin "refs/tags/$PRESERVE_TAG" >/dev/null 2>&1; then
    run git push origin --delete "refs/tags/$PRESERVE_TAG"
  fi
  for ref in $refs; do
    run git push origin --delete "$ref"
  done
  printf '\nRemaining remote branches and tags:\n'
  git ls-remote --heads --tags origin
}

step_check_clone() {
  local dir slug tmp shas
  dir="$(backup_dir "${1:-}")"
  shas="$dir/$SHAS_NAME"
  slug="$(repo_slug)"
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' EXIT
  printf '+ git clone https://github.com/%s %s/clone\n' "$slug" "$tmp"
  git clone --quiet "https://github.com/$slug" "$tmp/clone"
  printf '+ git -C clone rev-list --count main\n'
  [ "$(git -C "$tmp/clone" rev-list --count main)" = "1" ] || die "main in a fresh clone is not one commit"
  echo "ok: main has one commit"
  if [ -f "$shas" ]; then
    (cd "$tmp/clone" && check_py --after --known "$shas") \
      || echo "note: saved SHAs are still quoted above; replace them (not a history problem)"
  else
    echo "note: no saved SHA list at $shas, skipped the quoted-SHA check"
  fi
  echo "Reminder: refs/pull/N/head refs stay until GitHub Support removes them:"
  printf '  git ls-remote origin "refs/pull/*" | wc -l   # in the clone\n'
}

main() {
  local step="${1:-}"
  case "$step" in
    ""|-h|--help|help) usage; exit 0 ;;
    backup|orphan|verify|push|prune-remote|check-clone|support-request) ;;
    *) usage; die "unknown step: $step" ;;
  esac
  [ "$step" = "support-request" ] && { step_support_request; exit 0; }
  cd "$(git rev-parse --show-toplevel)"
  case "$step" in
    backup) step_backup "${2:-}" ;;
    orphan) step_orphan "${2:-}" ;;
    verify) step_verify ;;
    push) step_push ;;
    prune-remote) step_prune_remote ;;
    check-clone) step_check_clone "${2:-}" ;;
  esac
}

main "$@"
