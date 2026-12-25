"""Watched repos: mirror other people's GitHub repos locally so codemap can index them and an
audit can read what changed since the last look.

The watchlist is ``watch_repos.txt`` (tracked, reviewable): ``on|off | owner/repo | scope``.
GitHub stars feed it: ``--sync-stars`` appends every starred repo the file does not list yet as
``on``, so starring a repo is how one is added; flip a line to ``off`` to stop watching it.

Each ``on`` repo is cloned once into the mirror directory (``.codemap_watch/`` at the repo root,
gitignored; ``$CODEMAP_WATCH_DIR`` overrides) as a blobless partial clone, then fast-forwarded on
every run. ``state.json`` in the mirror records, per repo, the commit last pulled and the commit
last audited; ``--changes`` prints the log and diffstat between the two, and ``--mark-audited``
moves the audited commit up to HEAD.

Nothing in a mirrored repo is ever executed: git clones and fetches, the indexer parses.

Usage:
    uv run codemap-watch                      # clone or pull every `on` repo
    uv run codemap-watch --list               # the watchlist with mirror state
    uv run codemap-watch --sync-stars         # add new GitHub stars to the watchlist (needs gh)
    uv run codemap-watch --changes            # what moved since the last audit
    uv run codemap-watch --mark-audited [REPO ...]
    uv run codemap-watch --only owner/repo    # limit any of the above to named repos
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import structlog

from librarian.config import discover_root
from librarian.log_config import configure_logging

log = structlog.get_logger()

WATCH_FILE = Path(__file__).with_name("watch_repos.txt")
MIRROR_DIRNAME = ".codemap_watch"
STATE_FILENAME = "state.json"
REPO_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*/[A-Za-z0-9_.-]+$")
CLONE_TIMEOUT_S = 600
GIT_TIMEOUT_S = 120
MAX_LOG_LINES = 40


@dataclass(frozen=True)
class WatchedRepo:
    full_name: str  # owner/repo
    scope: str
    enabled: bool

    @property
    def slug(self) -> str:
        """The codemap repo_id and the mirror directory name: `owner--repo`, lower case."""
        return self.full_name.replace("/", "--").lower()

    @property
    def url(self) -> str:
        return f"https://github.com/{self.full_name}.git"


def mirror_dir() -> Path:
    env = os.environ.get("CODEMAP_WATCH_DIR")
    return Path(env).expanduser() if env else discover_root() / MIRROR_DIRNAME


def parse_watchlist(text: str) -> list[WatchedRepo]:
    """Parse `on|off | owner/repo | scope` lines; a malformed or repeated line is an error."""
    repos: list[WatchedRepo] = []
    seen: set[str] = set()
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|", 2)]
        if len(parts) != 3 or parts[0] not in ("on", "off") or not REPO_RE.match(parts[1]):
            raise ValueError(f"watch_repos line {number}: expected 'on|off | owner/repo | scope'")
        key = parts[1].lower()
        if key in seen:
            raise ValueError(f"watch_repos line {number}: {parts[1]} is listed twice")
        seen.add(key)
        repos.append(WatchedRepo(full_name=parts[1], scope=parts[2], enabled=parts[0] == "on"))
    return repos


def load_watchlist(path: Path | None = None) -> list[WatchedRepo]:
    path = path or WATCH_FILE
    return parse_watchlist(path.read_text()) if path.is_file() else []


def mirrored_repos(path: Path | None = None, mirror: Path | None = None) -> list[tuple[str, Path]]:
    """(slug, checkout path) of every `on` repo that has been cloned. The indexer adds these."""
    mirror = mirror or mirror_dir()
    return [
        (repo.slug, mirror / repo.slug)
        for repo in load_watchlist(path)
        if repo.enabled and (mirror / repo.slug / ".git").exists()
    ]


def _git(args: list[str], cwd: Path | None = None, timeout: int = GIT_TIMEOUT_S) -> str | None:
    """stdout of a git command, or None when it failed. Never prompts for credentials."""
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    command = ["git", *(["-C", str(cwd)] if cwd else []), *args]
    try:
        proc = subprocess.run(
            command, capture_output=True, text=True, timeout=timeout, check=False, env=env
        )
    except (OSError, subprocess.SubprocessError) as exc:
        log.warning("codemap_watch.git_failed", args=args[:2], error=str(exc))
        return None
    if proc.returncode != 0:
        log.warning("codemap_watch.git_failed", args=args[:2], stderr=proc.stderr.strip()[-300:])
        return None
    return proc.stdout


def load_state(mirror: Path) -> dict[str, dict[str, str]]:
    path = mirror / STATE_FILENAME
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError:
        log.warning("codemap_watch.state_unreadable", path=str(path))
        return {}
    return data if isinstance(data, dict) else {}


def save_state(mirror: Path, state: dict[str, dict[str, str]]) -> None:
    mirror.mkdir(parents=True, exist_ok=True)
    (mirror / STATE_FILENAME).write_text(json.dumps(state, indent=2, sort_keys=True) + "\n")


def pull(repo: WatchedRepo, mirror: Path) -> str | None:
    """Clone the repo if it is missing, else fetch it, then make the working tree match its
    upstream branch. Returns HEAD, or None on failure.

    The clone does not check out: the checkout is the reset below, which a later run repeats, so
    a blob fetch that dies half way leaves nothing a retry cannot finish. A mirror is never
    edited, so a hard reset loses nothing, and it follows an upstream that was force-pushed.
    """
    checkout = mirror / repo.slug
    if not (checkout / ".git").exists():
        mirror.mkdir(parents=True, exist_ok=True)
        cloned = _git(
            [
                "clone",
                "--filter=blob:none",
                "--no-tags",
                "--no-checkout",
                "--quiet",
                repo.url,
                str(checkout),
            ],
            timeout=CLONE_TIMEOUT_S,
        )
        if cloned is None:
            return None
    elif _git(["fetch", "--no-tags", "--quiet"], cwd=checkout) is None:
        return None
    reset = _git(
        ["reset", "--hard", "--quiet", "@{upstream}"], cwd=checkout, timeout=CLONE_TIMEOUT_S
    )
    if reset is None:
        return None
    head = _git(["rev-parse", "HEAD"], cwd=checkout)
    return head.strip() if head else None


def pull_all(repos: list[WatchedRepo], mirror: Path) -> dict[str, str]:
    """Pull every enabled repo and record its HEAD. Returns full_name -> 'new' | 'moved' |
    'unchanged' | 'failed'. A repo seen for the first time is audited from its first HEAD, so
    the first audit reads the repo as a whole and later ones read only what moved."""
    state = load_state(mirror)
    outcome: dict[str, str] = {}
    for repo in repos:
        if not repo.enabled:
            continue
        head = pull(repo, mirror)
        if head is None:
            outcome[repo.full_name] = "failed"
            continue
        entry = state.setdefault(repo.full_name, {})
        previous = entry.get("head")
        outcome[repo.full_name] = (
            "new" if previous is None else "unchanged" if previous == head else "moved"
        )
        entry["head"] = head
        entry["pulled"] = date.today().isoformat()
        log.info("codemap_watch.pulled", repo=repo.full_name, result=outcome[repo.full_name])
    save_state(mirror, state)
    return outcome


def changes(repo: WatchedRepo, mirror: Path, state: dict[str, dict[str, str]]) -> str | None:
    """A text report of what moved in `repo` since its last audit, or None when nothing did
    (or it has not been pulled). A repo never audited is reported as new, with no diff."""
    entry = state.get(repo.full_name, {})
    head = entry.get("head")
    if not head:
        return None
    audited = entry.get("audited")
    if audited == head:
        return None
    checkout = mirror / repo.slug
    title = f"## {repo.full_name} ({repo.scope})\n"
    if not audited:
        return f"{title}never audited; HEAD {head[:12]}; read it as a whole at {checkout}\n"
    span = f"{audited}..{head}"
    commits = (_git(["log", "--oneline", "--no-decorate", span], cwd=checkout) or "").splitlines()
    stat = _git(["diff", "--stat", "--stat-width=100", span], cwd=checkout) or ""
    shown = commits[:MAX_LOG_LINES]
    more = f"... and {len(commits) - len(shown)} more\n" if len(commits) > len(shown) else ""
    return (
        f"{title}{len(commits)} commit(s), {audited[:12]}..{head[:12]}, checkout {checkout}\n"
        + "\n".join(shown)
        + ("\n" if shown else "")
        + more
        + stat
    )


def mark_audited(repos: list[WatchedRepo], mirror: Path) -> list[str]:
    """Set each pulled repo's audited commit to its HEAD. Returns the names that were moved."""
    state = load_state(mirror)
    moved: list[str] = []
    for repo in repos:
        entry = state.get(repo.full_name, {})
        head = entry.get("head")
        if head and entry.get("audited") != head:
            entry["audited"] = head
            entry["audited_on"] = date.today().isoformat()
            moved.append(repo.full_name)
    save_state(mirror, state)
    return moved


def starred() -> list[tuple[str, str]] | None:
    """(owner/repo, description) of the signed-in user's GitHub stars via `gh`; None when gh is
    missing or not signed in."""
    try:
        proc = subprocess.run(
            [
                "gh",
                "api",
                "user/starred",
                "--paginate",
                "--jq",
                '.[] | [.full_name, (.description // "")] | @tsv',
            ],
            capture_output=True,
            text=True,
            timeout=GIT_TIMEOUT_S,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    stars: list[tuple[str, str]] = []
    for line in proc.stdout.splitlines():
        name, _, description = line.partition("\t")
        if REPO_RE.match(name):
            stars.append((name, description))
    return stars


def _scope_text(description: str) -> str:
    """One line, no column separator, capped: a description is someone else's text."""
    return " ".join(description.replace("|", "/").split())[:100] or "starred"


def sync_stars(path: Path, stars: list[tuple[str, str]]) -> list[str]:
    """Append stars the watchlist does not list yet, as `on`. Existing lines are never changed,
    so a repo turned `off` stays off. Returns the names added."""
    known = {repo.full_name.lower() for repo in load_watchlist(path)}
    added = [(name, desc) for name, desc in stars if name.lower() not in known]
    if added:
        text = path.read_text() if path.is_file() else ""
        if text and not text.endswith("\n"):
            text += "\n"
        text += f"\n# Starred, added {date.today().isoformat()}\n"
        text += "".join(f"on  | {name} | {_scope_text(desc)}\n" for name, desc in added)
        path.write_text(text)
    return [name for name, _ in added]


def _select(repos: list[WatchedRepo], only: list[str] | None) -> list[WatchedRepo]:
    if not only:
        return repos
    wanted = {name.lower() for name in only}
    unknown = wanted - {repo.full_name.lower() for repo in repos}
    if unknown:
        raise ValueError(f"not in the watchlist: {', '.join(sorted(unknown))}")
    # Naming a repo is the opt-in, so an `off` line can be tried without editing the file.
    return [
        WatchedRepo(repo.full_name, repo.scope, enabled=True)
        for repo in repos
        if repo.full_name.lower() in wanted
    ]


def main(argv: list[str] | None = None) -> int:
    configure_logging()
    p = argparse.ArgumentParser(description="Mirror watched GitHub repos for codemap and audits")
    p.add_argument("--watch-file", type=Path, default=WATCH_FILE)
    p.add_argument("--only", nargs="+", metavar="OWNER/REPO", help="limit to these repos")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="print the watchlist with mirror state")
    mode.add_argument("--sync-stars", action="store_true", help="add new GitHub stars as `on`")
    mode.add_argument("--changes", action="store_true", help="what moved since the last audit")
    mode.add_argument(
        "--mark-audited", nargs="*", metavar="OWNER/REPO", help="set audited = HEAD (all, or named)"
    )
    args = p.parse_args(argv)

    if args.sync_stars:
        stars = starred()
        if stars is None:
            print("could not read stars: is `gh` installed and signed in?", file=sys.stderr)
            return 1
        added = sync_stars(args.watch_file, stars)
        print(f"{len(added)} new star(s) added to {args.watch_file.name}")
        for name in added:
            print(f"  on  {name}")
        return 0

    try:
        only = args.only or (args.mark_audited or None)
        repos = _select(load_watchlist(args.watch_file), only)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    mirror = mirror_dir()

    if args.list:
        state = load_state(mirror)
        for repo in repos:
            entry = state.get(repo.full_name, {})
            head, audited = entry.get("head"), entry.get("audited")
            status = (
                "not pulled" if not head else "audited" if head == audited else "changes pending"
            )
            print(f"{'on ' if repo.enabled else 'off'} {repo.full_name:<58} {status}")
        return 0

    if args.changes:
        state = load_state(mirror)
        reports = [r for repo in repos if repo.enabled and (r := changes(repo, mirror, state))]
        print("\n".join(reports) if reports else "nothing moved since the last audit")
        return 0

    if args.mark_audited is not None:
        moved = mark_audited([repo for repo in repos if repo.enabled], mirror)
        print(f"{len(moved)} repo(s) marked audited")
        return 0

    outcome = pull_all(repos, mirror)
    for name, result in outcome.items():
        print(f"{result:<10} {name}")
    counts = {r: sum(1 for v in outcome.values() if v == r) for r in set(outcome.values())}
    print("watch: " + (", ".join(f"{n} {r}" for r, n in sorted(counts.items())) or "no repos on"))
    return 1 if outcome and all(v == "failed" for v in outcome.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
