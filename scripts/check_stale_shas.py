"""List commit SHAs quoted in tracked files; they stop resolving once history is replaced.

Run it BEFORE the history rewrite (`docs`, comments and notes that quote a commit will 404 in a
fresh clone):

    uv run --no-project python scripts/check_stale_shas.py --save /path/to/shas.json

It scans tracked text files for tokens of 7 to 40 lowercase hex characters (at least one letter and
one digit) and reports those that resolve to a commit in this repository. Action pins, checksums,
colours and ids do not resolve to a commit here, so no allowlist is needed.

Run it AFTER the rewrite, in the fresh clone, with the saved list:

    uv run --no-project python scripts/check_stale_shas.py --after --known /path/to/shas.json

That reports every saved token still written in the tree. Exit 0 when nothing is found, 1 when
something is, 2 on a usage or git error. Skipped: binary files, lockfiles, `data/raw/`, symlinks
and anything under a `private/` directory (never opened).

`.gitleaksignore` is read separately, not as ordinary text: its entries of the form
`<commit>:<path>:<rule>[:<line>]` whose commit resolves today are listed in their own section
(commit, path, rule id only). The rewrite removes those commits, so delete the entries instead of
replacing them. They count toward exit 1 in the default mode and are not part of `--after`.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent

GITLEAKSIGNORE = ".gitleaksignore"
FULL_SHA_RE = re.compile(r"[0-9a-f]{40}")
SHA_RE = re.compile(r"\b[0-9a-f]{7,40}\b")
LOCKFILES = {
    "uv.lock",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "poetry.lock",
    "Cargo.lock",
    "Pipfile.lock",
    "composer.lock",
    "Gemfile.lock",
}


class GitError(RuntimeError):
    """A git command failed or the directory is not a repository."""


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    sha: str  # as written in the file
    full: str = ""  # resolved commit id (default mode only)
    subject: str = ""


def _git(root: Path, *args: str, stdin: str | None = None) -> str:
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), *args],
            input=stdin,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as exc:
        raise GitError(f"cannot run git: {exc}") from exc
    if proc.returncode != 0:
        raise GitError(f"git {' '.join(args[:2])} failed: {proc.stderr.strip()}")
    return proc.stdout


def skipped(path: str) -> bool:
    """True for paths never opened: private/ trees, data/raw/, lockfiles."""
    parts = PurePosixPath(path).parts
    if "private" in parts[:-1] or parts[0] == "private":
        return True
    if parts[:2] == ("data", "raw"):
        return True
    return parts[-1] in LOCKFILES or path == GITLEAKSIGNORE


def tracked_files(root: Path) -> list[str]:
    out = _git(root, "ls-files", "-z")
    return [p for p in out.split("\0") if p and not skipped(p)]


def is_candidate(token: str) -> bool:
    return any(c.isalpha() for c in token) and any(c.isdigit() for c in token)


def scan(root: Path, wanted: set[str] | None = None) -> list[Finding]:
    """Every candidate token (or, with `wanted`, every occurrence of those exact tokens)."""
    found: list[Finding] = []
    for rel in tracked_files(root):
        p = root / rel
        if p.is_symlink() or not p.is_file():
            continue
        try:
            data = p.read_bytes()
        except OSError:
            continue
        if b"\0" in data[:8192]:
            continue
        for n, line in enumerate(data.decode("utf-8", errors="replace").splitlines(), 1):
            for m in SHA_RE.finditer(line):
                tok = m.group(0)
                if wanted is not None:
                    if tok in wanted:
                        found.append(Finding(rel, n, tok))
                elif is_candidate(tok):
                    found.append(Finding(rel, n, tok))
    return found


def resolve_commits(root: Path, tokens: set[str]) -> dict[str, str]:
    """Map each token that names a commit here to its full id (one batched git call)."""
    if not tokens:
        return {}
    ordered = sorted(tokens)
    out = _git(
        root, "cat-file", "--batch-check", stdin="".join(f"{t}^{{commit}}\n" for t in ordered)
    )
    result: dict[str, str] = {}
    for tok, line in zip(ordered, out.splitlines(), strict=False):
        parts = line.split()
        if len(parts) == 3 and parts[1] == "commit":
            result[tok] = parts[0]
    return result


def subjects(root: Path, fulls: set[str]) -> dict[str, str]:
    if not fulls:
        return {}
    out = _git(root, "log", "--no-walk=unsorted", "--format=%H%x00%s", *sorted(fulls))
    return dict(line.split("\0", 1) for line in out.splitlines() if "\0" in line)


def find_stale(root: Path) -> list[Finding]:
    hits = scan(root)
    resolved = resolve_commits(root, {f.sha for f in hits})
    subj = subjects(root, set(resolved.values()))
    return [
        Finding(f.path, f.line, f.sha, resolved[f.sha], subj.get(resolved[f.sha], ""))
        for f in hits
        if f.sha in resolved
    ]


@dataclass(frozen=True)
class IgnoreEntry:
    commit: str
    path: str
    rule: str
    line: int  # line in .gitleaksignore


def find_ignore_entries(root: Path) -> list[IgnoreEntry]:
    """`.gitleaksignore` fingerprints whose commit still resolves here (delete after the rewrite)."""
    f = root / GITLEAKSIGNORE
    if f.is_symlink() or not f.is_file():
        return []
    parsed: list[IgnoreEntry] = []
    for n, raw in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        parts = text.split(":")
        if len(parts) >= 3 and FULL_SHA_RE.fullmatch(parts[0]):
            parsed.append(IgnoreEntry(parts[0], parts[1], parts[2], n))
    resolved = resolve_commits(root, {e.commit for e in parsed})
    return [e for e in parsed if e.commit in resolved]


def render_ignore(entries: list[IgnoreEntry]) -> str:
    lines = [f"{GITLEAKSIGNORE}: entries for commits the rewrite removes (delete them afterwards)"]
    lines += [f"  {GITLEAKSIGNORE}:{e.line}: {e.commit} {e.path} {e.rule}" for e in entries]
    lines.append(f"{len(entries)} entr(ies) to delete")
    return "\n".join(lines)


def find_remaining(root: Path, known: set[str]) -> list[Finding]:
    return scan(root, wanted=known)


def render(findings: list[Finding]) -> str:
    by_path: dict[str, list[Finding]] = defaultdict(list)
    for f in findings:
        by_path[f.path].append(f)
    lines: list[str] = []
    for path in sorted(by_path):
        lines.append(path)
        for f in sorted(by_path[path], key=lambda x: x.line):
            tail = f"  ({f.subject})" if f.subject else ""
            lines.append(f"  {path}:{f.line}: {f.sha}{tail}")
    tokens = len({f.sha for f in findings})
    lines.append(f"{len(findings)} reference(s), {tokens} distinct SHA(s), {len(by_path)} file(s)")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Find commit SHAs quoted in tracked files.")
    ap.add_argument("--repo", type=Path, default=ROOT, help="repository root (default: this one)")
    ap.add_argument("--save", type=Path, metavar="PATH", help="write the findings to PATH (JSON)")
    ap.add_argument("--after", action="store_true", help="after the rewrite: needs --known")
    ap.add_argument("--known", type=Path, metavar="PATH", help="a file written by --save")
    ap.add_argument("--json", action="store_true", help="machine output on stdout")
    args = ap.parse_args(argv)

    if args.after and not args.known:
        ap.error("--after needs --known PATH")
    if args.known and not args.after:
        ap.error("--known only makes sense with --after")
    if args.after and args.save:
        ap.error("--save is for the default mode")

    try:
        _git(args.repo, "rev-parse", "--git-dir")
        ignores: list[IgnoreEntry] = []
        if args.after:
            try:
                saved = json.loads(args.known.read_text(encoding="utf-8"))
                known = {str(t) for t in saved["tokens"]}
            except (OSError, ValueError, KeyError, TypeError) as exc:
                print(f"ERROR cannot read {args.known}: {exc}", file=sys.stderr)
                return 2
            findings = find_remaining(args.repo, known)
        else:
            findings = find_stale(args.repo)
            ignores = find_ignore_entries(args.repo)
    except GitError as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2

    if args.save:
        payload = {
            "tokens": sorted({f.sha for f in findings}),
            "findings": [asdict(f) for f in findings],
        }
        try:
            args.save.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        except OSError as exc:
            print(f"ERROR cannot write {args.save}: {exc}", file=sys.stderr)
            return 2

    if args.json:
        payload = {
            "findings": [asdict(f) for f in findings],
            "gitleaksignore": [asdict(e) for e in ignores],
        }
        print(json.dumps(payload, indent=2))
    else:
        if findings:
            print(render(findings))
        if ignores:
            print(render_ignore(ignores))
        if not findings and not ignores:
            print("ok: none of the saved SHAs remain" if args.after else "ok: no commit SHAs found")
    return 1 if findings or ignores else 0


if __name__ == "__main__":
    sys.exit(main())
