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
    uv run codemap-watch --changes --next 3   # only the 3 repos longest without an audit
    uv run codemap-watch --diff SHA --only owner/repo   # one commit's patch, capped
    uv run codemap-watch --mark-audited [REPO ...]
    uv run codemap-watch --only owner/repo    # limit any of the above to named repos
    uv run codemap-watch --discover           # new, fast-growing repos not on the list (needs gh)

``--discover`` only proposes: it searches GitHub by topic for repos created in the last
``--since-days`` days, ranks them by stars gained per day, and writes the ones the watchlist does
not have to ``candidates.md`` in the mirror directory. Starring one is what adds it.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, replace
from datetime import date, timedelta
from pathlib import Path

import structlog

from librarian.config import discover_root
from librarian.log_config import configure_logging
from librarian.sanitize import code_span, sanitize_text, strip_invisible

log = structlog.get_logger()

WATCH_FILE = Path(__file__).with_name("watch_repos.txt")
MIRROR_DIRNAME = ".codemap_watch"
STATE_FILENAME = "state.json"
WATCHLIST_FILENAME = "watch_repos.txt"
REPO_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*/[A-Za-z0-9_.-]+$")
CLONE_TIMEOUT_S = 600
GIT_TIMEOUT_S = 120
MAX_LOG_LINES = 40
MAX_SUBJECT_CHARS = 200
# `--diff` prints one commit's patch, capped: past this the audit reads the files in the checkout.
MAX_DIFF_LINES = 600
_SHA = re.compile(r"[0-9a-fA-F]{7,40}")
CANDIDATES_FILENAME = "candidates.md"
AUDITS_DIRNAME = "audits"
BACKLOG_FILENAME = "backlog.md"
OVERVIEW_FILENAME = "overview.md"
BACKLOG_LINE_RE = re.compile(r"^- \[(?P<box>[ x])\] (?P<id>B\d+) \| (?P<rest>.+)$")
BACKLOG_PRIORITY_RE = re.compile(r"P[123]")
CHECKLIST_FILENAME = "checklist.md"
CHECKLIST_ROW_RE = re.compile(r"^\| (?P<code>[A-Z]\d{1,2}) \| (?P<check>(?:[^|\\]|\\.)+?) \|")
CHECKLIST_CODE_RE = re.compile(r"\b[A-Z]\d{1,2}\b")
# GitHub topics searched by --discover, narrowest first (each takes its quota in this order).
DISCOVER_TOPICS = (
    "reinforcement-learning",
    "llm-evaluation",
    "context-engineering",
    "data-engineering",
    "mcp",
    "rag",
    "machine-learning",
    "agentic-ai",
    "ai-agents",
    "llm",
)
DISCOVER_PER_TOPIC = 30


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
    local = mirror_dir() / WATCHLIST_FILENAME
    if path == WATCH_FILE and os.environ.get("CODEMAP_WATCH_DIR") and local.is_file():
        path = local  # a mirror directory that brings its own list (the injection check's fixture)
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
    raw = _git(["log", "--oneline", "--no-decorate", span], cwd=checkout) or ""
    # Subjects are the upstream author's text: stripped of invisible characters, capped, and shown
    # in a code span so a backtick or a Markdown heading in one cannot reshape the report.
    commits = [code_span(line, MAX_SUBJECT_CHARS) for line in raw.splitlines()]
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


def commit_diff(repo: WatchedRepo, mirror: Path, sha: str) -> str | None:
    """One commit's subject, diff stat and patch in `repo`'s mirror, the patch capped at
    MAX_DIFF_LINES, or None when `sha` is not a commit on the mirrored HEAD's history.

    The audit job reads a commit this way instead of through a git rule of its own: `sha` must
    look like a hash (so it can never be read as an option) and be an ancestor of the pulled HEAD,
    and every line is stripped of invisible characters, since the patch is a stranger's text."""
    if not _SHA.fullmatch(sha):
        return None
    head = load_state(mirror).get(repo.full_name, {}).get("head")
    checkout = mirror / repo.slug
    if not head or not checkout.is_dir():
        return None
    full = (
        _git(["rev-parse", "--verify", "--quiet", f"{sha}^{{commit}}"], cwd=checkout) or ""
    ).strip()
    if not full or _git(["merge-base", "--is-ancestor", full, head], cwd=checkout) is None:
        return None
    subject = _git(["log", "-1", "--format=%s", full], cwd=checkout) or ""
    stat = _git(["show", "--format=", "--stat", "--stat-width=100", full], cwd=checkout) or ""
    patch = _git(
        ["show", "--format=", "--patch", "--no-color", "--no-ext-diff", "--no-textconv", full],
        cwd=checkout,
    )
    lines = [strip_invisible(line) for line in (patch or "").splitlines()]
    shown = lines[:MAX_DIFF_LINES]
    more = (
        f"... {len(lines) - len(shown)} more line(s); read the files at {checkout}\n"
        if len(lines) > len(shown)
        else ""
    )
    return (
        f"## {repo.full_name} {full[:12]} {code_span(subject, MAX_SUBJECT_CHARS)}\n"
        + stat
        + "\n".join(shown)
        + ("\n" if shown else "")
        + more
    )


def audit_order(repos: list[WatchedRepo], state: dict[str, dict[str, str]]) -> list[WatchedRepo]:
    """Repos never audited first (in list order), then the longest since their last audit."""
    return sorted(repos, key=lambda r: state.get(r.full_name, {}).get("audited_on", ""))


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
    return sanitize_text(description.replace("|", "/"), 100) or "starred"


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


@dataclass(frozen=True)
class Candidate:
    full_name: str
    stars: int
    created: str  # YYYY-MM-DD
    per_day: float  # stars per day since creation: the growth signal
    language: str
    description: str
    topics: tuple[str, ...]  # the searched topics it turned up under


def search_topic(topic: str, since: date, min_stars: int) -> list[dict] | None:
    """Repos under `topic` created on or after `since` with at least `min_stars`, most starred
    first, via `gh`. None when the search failed."""
    query = f"topic:{topic} created:>={since.isoformat()} stars:>={min_stars} archived:false"
    try:
        proc = subprocess.run(
            [
                "gh",
                "api",
                "-X",
                "GET",
                "search/repositories",
                "-f",
                f"q={query}",
                "-f",
                "sort=stars",
                "-f",
                f"per_page={DISCOVER_PER_TOPIC}",
                "--jq",
                ".items",
            ],
            capture_output=True,
            text=True,
            timeout=GIT_TIMEOUT_S,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        log.warning("codemap_watch.search_failed", topic=topic, stderr=proc.stderr.strip()[-200:])
        return None
    try:
        items = json.loads(proc.stdout or "[]")
    except json.JSONDecodeError:
        return None
    return items if isinstance(items, list) else None


def rank_candidates(
    found: dict[str, list[dict]], known: set[str], today: date, per_topic: int
) -> list[Candidate]:
    """Merge per-topic search results, drop what the watchlist already lists (`known`, lower
    case), and keep the `per_topic` fastest-growing (stars per day since creation) under each topic, in
    the order the topics were searched; a repo is listed once, under the first topic that takes it,
    which leads its `topics`. Forks and malformed rows are dropped."""
    merged: dict[str, Candidate] = {}
    for topic, items in found.items():
        for item in items:
            name = item.get("full_name")
            stars = item.get("stargazers_count")
            created = str(item.get("created_at") or "")[:10]
            if not isinstance(name, str) or not REPO_RE.match(name) or not isinstance(stars, int):
                continue
            if name.lower() in known or item.get("fork"):
                continue
            try:
                age_days = max((today - date.fromisoformat(created)).days, 1)
            except ValueError:
                continue
            previous = merged.get(name.lower())
            merged[name.lower()] = Candidate(
                full_name=name,
                stars=stars,
                created=created,
                per_day=round(stars / age_days, 1),
                language=str(item.get("language") or "-"),
                description=_scope_text(str(item.get("description") or "")),
                topics=(*(previous.topics if previous else ()), topic),
            )
    ranked = sorted(merged.values(), key=lambda c: (-c.per_day, c.full_name.lower()))
    # A quota per topic, narrow topics first: one ranking over everything is taken over by
    # whatever went viral under the broad topics, and the narrow subjects never show.
    chosen: list[Candidate] = []
    taken: set[str] = set()
    for topic in found:
        picks = [c for c in ranked if topic in c.topics and c.full_name not in taken][:per_topic]
        taken.update(c.full_name for c in picks)
        chosen += [replace(c, topics=(topic, *(t for t in c.topics if t != topic))) for c in picks]
    return chosen


def candidates_report(candidates: list[Candidate], since: date, today: date) -> str:
    lines = [
        f"# Repo candidates, {today.isoformat()}",
        "",
        f"Created since {since.isoformat()}, not on the watchlist: the fastest-growing per topic.",
        "Descriptions are the repo owners' own text. Star a repo on GitHub and run",
        "`uv run codemap-watch --sync-stars` to watch it.",
        "",
        "| stars/day | stars | created | repo | language | topics | description |",
        "|---:|---:|---|---|---|---|---|",
    ]
    lines += [
        f"| {c.per_day} | {c.stars} | {c.created} | {c.full_name} | {c.language} "
        f"| {', '.join(c.topics)} | {c.description} |"
        for c in candidates
    ]
    return "\n".join(lines) + "\n"


def discover(
    path: Path, mirror: Path, since_days: int, min_stars: int, per_topic: int
) -> list[Candidate] | None:
    """Search every topic, rank, and write `candidates.md`. None when every search failed."""
    today = date.today()
    since = today - timedelta(days=since_days)
    found: dict[str, list[dict]] = {}
    for topic in DISCOVER_TOPICS:
        items = search_topic(topic, since, min_stars)
        if items is not None:
            found[topic] = items
    if not found:
        return None
    known = {repo.full_name.lower() for repo in load_watchlist(path)}
    candidates = rank_candidates(found, known, today, per_topic)
    mirror.mkdir(parents=True, exist_ok=True)
    (mirror / CANDIDATES_FILENAME).write_text(candidates_report(candidates, since, today))
    log.info("codemap_watch.discovered", topics=len(found), candidates=len(candidates))
    return candidates


@dataclass(frozen=True)
class BacklogItem:
    """One line of the audit backlog: `- [ ] B001 | P2 | course | owner/repo | title | effort | ref`."""

    id: str
    priority: str
    lands_in: str
    repo: str
    title: str
    effort: str
    ref: str
    state: str


def parse_backlog(text: str) -> list[BacklogItem]:
    """The Open and Filed lines of the backlog. A line with no priority field reads as `P?`."""
    items: list[BacklogItem] = []
    section = ""
    for line in text.splitlines():
        if line.startswith("## "):
            section = line[3:].strip().lower()
            continue
        match = BACKLOG_LINE_RE.match(line)
        if section not in ("open", "filed") or not match:
            continue
        fields = [f.strip() for f in match.group("rest").split("|")]
        priority = fields.pop(0) if fields and BACKLOG_PRIORITY_RE.fullmatch(fields[0]) else "P?"
        if len(fields) < 5:
            continue
        lands_in, repo, *title, effort, ref = fields
        state = "done" if match.group("box") == "x" else section
        items.append(
            BacklogItem(
                match.group("id"), priority, lands_in, repo, " | ".join(title), effort, ref, state
            )
        )
    return items


def parse_checklist_titles(text: str) -> dict[str, str]:
    """Checklist code -> its "Check" column, from the rows of the generated `checklist.md`."""
    titles: dict[str, str] = {}
    for line in text.splitlines():
        match = CHECKLIST_ROW_RE.match(line)
        if match:
            titles[match.group("code")] = match.group("check").replace("\\|", "|").strip()
    return titles


def gloss_ref(ref: str, titles: dict[str, str]) -> str:
    """`ref` with each checklist code in its `parity.md` part followed by its title in brackets.
    A code with no checklist row raises: the glossary is out of step with the backlog."""
    if not titles or not ref.startswith("parity.md"):
        return ref
    head, sep, tail = ref.partition(";")

    def gloss(match: re.Match[str]) -> str:
        code = match.group(0)
        if code not in titles:
            raise ValueError(f"backlog ref names {code}, which has no row in {CHECKLIST_FILENAME}")
        return f"{code} ({titles[code]})"

    return CHECKLIST_CODE_RE.sub(gloss, head) + sep + tail


def render_backlog_overview(
    items: list[BacklogItem], today: date, titles: dict[str, str] | None = None
) -> str:
    """The same items twice: ranked by priority, then grouped by source repo. With `titles`
    (from the checklist), codes in an item's ref print with their title."""
    titles = titles or {}
    row = "| {i.id} | {i.priority} | {i.lands_in} | {i.effort} | {i.title} | {i.repo} | {i.state} |"
    ranked = sorted(items, key=lambda i: (i.priority, i.id))
    by_repo: dict[str, list[BacklogItem]] = {}
    for item in ranked:
        by_repo.setdefault(item.repo, []).append(item)
    lines = [
        f"# Audit backlog overview, {today.isoformat()}",
        "",
        f"Generated from `{BACKLOG_FILENAME}` by `codemap-watch --backlog`; edit that file, "
        "not this one.",
        f"{len(items)} item(s) from {len(by_repo)} repo(s).",
        "",
        "## By priority",
        "",
        "| id | prio | lands in | effort | title | from | state |",
        "|---|---|---|---|---|---|---|",
        *(row.format(i=item) for item in ranked),
        "",
        "## By repo",
    ]
    for repo in sorted(by_repo, key=str.lower):
        lines += ["", f"### {repo}"]
        lines += [
            f"- {i.priority} {i.id} ({i.lands_in}, {i.effort}, {i.state}): {i.title} [{gloss_ref(i.ref, titles)}]"
            for i in by_repo[repo]
        ]
    return "\n".join(lines) + "\n"


def write_backlog_overview(mirror: Path, today: date) -> tuple[Path, int] | None:
    """Write `audits/overview.md` from the backlog. None when there is no backlog yet."""
    audits = mirror / AUDITS_DIRNAME
    backlog = audits / BACKLOG_FILENAME
    if not backlog.is_file():
        return None
    items = parse_backlog(backlog.read_text(encoding="utf-8"))
    checklist = audits / CHECKLIST_FILENAME
    titles = (
        parse_checklist_titles(checklist.read_text(encoding="utf-8")) if checklist.is_file() else {}
    )
    out = audits / OVERVIEW_FILENAME
    out.write_text(render_backlog_overview(items, today, titles), encoding="utf-8")
    return out, len(items)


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
        "--diff", metavar="SHA", help="one commit's patch (capped); needs --only OWNER/REPO"
    )
    mode.add_argument(
        "--discover", action="store_true", help="propose new fast-growing repos (writes a report)"
    )
    mode.add_argument(
        "--mark-audited", nargs="*", metavar="OWNER/REPO", help="set audited = HEAD (all, or named)"
    )
    mode.add_argument(
        "--backlog", action="store_true", help="write audits/overview.md from the audit backlog"
    )
    p.add_argument("--next", type=int, metavar="N", help="--changes: only the N longest unaudited")
    p.add_argument("--since-days", type=int, default=120, help="--discover: created within N days")
    p.add_argument(
        "--min-stars", type=int, default=500, help="--discover: at least this many stars"
    )
    p.add_argument("--per-topic", type=int, default=5, help="--discover: candidates per topic")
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

    if args.backlog:
        written = write_backlog_overview(mirror_dir(), date.today())
        if written is None:
            print("no audit backlog yet: run /repo-audit first", file=sys.stderr)
            return 1
        print(f"{written[1]} item(s) written to {written[0]}")
        return 0

    if args.discover:
        found = discover(
            args.watch_file, mirror_dir(), args.since_days, args.min_stars, args.per_topic
        )
        if found is None:
            print("search failed: is `gh` installed and signed in?", file=sys.stderr)
            return 1
        for c in found:
            print(
                f"{c.topics[0]:<22} {c.per_day:>7}/day {c.stars:>7}  {c.full_name}  {c.description}"
            )
        print(f"{len(found)} candidate(s) written to {mirror_dir() / CANDIDATES_FILENAME}")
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
        ordered = audit_order(repos, state) if args.next else repos
        reports = [r for repo in ordered if repo.enabled and (r := changes(repo, mirror, state))]
        if args.next:
            reports = reports[: args.next]
        print("\n".join(reports) if reports else "nothing moved since the last audit")
        return 0

    if args.diff:
        if len(repos) != 1 or not args.only:
            print("--diff needs exactly one repo: --only OWNER/REPO", file=sys.stderr)
            return 1
        report = commit_diff(repos[0], mirror, args.diff)
        if report is None:
            print(f"{args.diff}: not a commit in the {repos[0].full_name} mirror", file=sys.stderr)
            return 1
        print(report, end="")
        return 0

    if args.mark_audited is not None:
        if not args.mark_audited and not sys.stdin.isatty():
            # A bare --mark-audited marks every repo; unattended runs must name what they read.
            print("name the repos to mark when not at a terminal", file=sys.stderr)
            return 1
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
