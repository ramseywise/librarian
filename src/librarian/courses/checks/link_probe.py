"""Probe the external (http/https) links in the public lessons. Report only: always exits 0.

    librarian courses check link-probe [--root DIR] [--out FILE] [--no-probe] [--limit N]

`link_check` verifies relative links; this is its external twin. It collects every http(s) URL in
`data/courses/**/*.md` (any `private/` directory skipped), counts links and hosts, de-duplicates and
probes each unique URL once: HEAD, then GET when HEAD is refused (405/501) or fails, with a timeout,
one retry, bounded concurrency, a minimum gap between requests to one host and a generic
User-Agent. Hosts on IGNORED_HOSTS are counted but never contacted.

Dead links are 404/410 and other 4xx/5xx that are not rate limits or bot blocks. 429 and 403 (and
999, LinkedIn's) are reported apart as `blocked`, since a CI-less laptop probe cannot tell them from
a dead page. The report goes to stdout and to `.cache/link-probe.md` (gitignored), never into
`data/courses/`. `--no-probe` only counts.
"""

from __future__ import annotations

import argparse
import asyncio
import re
import sys
import time
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

import httpx

from librarian.config import get_settings
from librarian.courses.checks.common import default_root, public_files
from librarian.log_config import get_logger

log = get_logger(__name__)

# Hosts never probed: leetcode.com blocks automated clients; doi.org (first run, 2026-12-27: 78 of
# ~900 DOIs came back 403/429 and 24 more 503, all publisher bot blocks seen through its redirects);
# the rest are illustrative. Reserved placeholder TLDs (RFC 2606: .test .example .invalid) are
# skipped too.
IGNORED_HOSTS = frozenset(
    {
        "leetcode.com",
        "doi.org",
        "localhost",
        "127.0.0.1",
        "0.0.0.0",
        "example.com",
        "example.org",
    }
)
RESERVED_TLDS = frozenset({"test", "example", "invalid"})
USER_AGENT = "course-link-probe/1.0 (report-only link checker)"
TIMEOUT_S = 15.0
CONCURRENCY = 16
HOST_GAP_S = 1.0  # minimum seconds between two requests to the same host
BLOCKED_STATUSES = frozenset({401, 403, 429, 999})
HEAD_REFUSED = frozenset({400, 403, 404, 405, 406, 501})  # worth a GET before believing the HEAD

_URL_RE = re.compile(r"https?://[^\s<>\"'`\]\[|\\^{}]+", re.I)
# A real hostname: ASCII labels with a dot (drops placeholders like `https://...`, `https://…`)
_HOST_RE = re.compile(r"^(?:[a-z0-9-]+\.)+[a-z0-9-]+$|^localhost$")
_TRAILING = ".,;:!?*_~>"
ARXIV_HOSTS = frozenset({"arxiv.org", "www.arxiv.org", "export.arxiv.org"})


def clean_url(raw: str) -> str:
    """Strip trailing prose punctuation and an unbalanced closing paren from a matched URL."""
    url = raw
    while url:
        if url[-1] in _TRAILING or (url.endswith(")") and url.count(")") > url.count("(")):
            url = url[:-1]
        else:
            break
    return url.split("#", 1)[0] if "#" in url else url


def host_of(url: str) -> str:
    """Lower-case hostname without port or userinfo; empty when the URL has none."""
    try:
        return (urlsplit(url).hostname or "").lower()
    except ValueError:
        return ""


def extract_urls(text: str) -> list[str]:
    """Every http(s) URL in `text`, in order, repeats kept. Anchors are dropped."""
    urls = (clean_url(m.group(0)) for m in _URL_RE.finditer(text))
    return [u for u in urls if _HOST_RE.match(host_of(u))]


def is_ignored(url: str, ignored: Iterable[str] = IGNORED_HOSTS) -> bool:
    """Whether the URL's host is on the ignore list (a listed host or any of its subdomains)."""
    host = host_of(url)
    if host.rsplit(".", 1)[-1] in RESERVED_TLDS:
        return True
    return any(host == h or host.endswith("." + h) for h in ignored)


def is_arxiv(url: str) -> bool:
    return host_of(url) in ARXIV_HOSTS


@dataclass
class Inventory:
    """What the lessons link to: every occurrence, and the files each unique URL appears in."""

    files_scanned: int = 0
    total_links: int = 0
    files: dict[str, set[str]] = field(default_factory=lambda: defaultdict(set))
    link_counts: Counter[str] = field(default_factory=Counter)  # url -> occurrences

    @property
    def unique_urls(self) -> list[str]:
        return sorted(self.files)

    def host_links(self) -> Counter[str]:
        """Occurrences per host."""
        out: Counter[str] = Counter()
        for url, n in self.link_counts.items():
            out[host_of(url)] += n
        return out

    def arxiv_links(self) -> int:
        return sum(n for u, n in self.link_counts.items() if is_arxiv(u))

    def probeable(self, ignored: Iterable[str] = IGNORED_HOSTS) -> list[str]:
        ig = tuple(ignored)
        return [u for u in self.unique_urls if not is_ignored(u, ig)]


def collect(root: Path) -> Inventory:
    """Scan every public markdown file under `root` (any `private/` directory skipped)."""
    inv = Inventory()
    for name in public_files(root):
        if not name.endswith(".md") or "private" in Path(name).parts:
            continue
        try:
            text = (root / name).read_text(encoding="utf-8")
        except OSError:
            continue
        inv.files_scanned += 1
        for url in extract_urls(text):
            inv.total_links += 1
            inv.link_counts[url] += 1
            inv.files[url].add(name)
    return inv


# --- probing ------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Result:
    url: str
    status: int | None  # None: no HTTP response
    kind: str  # "2xx" | "3xx" | "4xx" | "5xx" | "timeout" | "error"
    detail: str = ""


def classify(status: int | None, detail: str = "") -> str:
    if status is None:
        return "timeout" if detail == "timeout" else "error"
    return f"{status // 100}xx" if 200 <= status < 600 else "error"


def is_blocked(result: Result) -> bool:
    return result.status in BLOCKED_STATUSES


def is_dead(result: Result) -> bool:
    """4xx/5xx that is not a rate limit or bot block."""
    return result.kind in {"4xx", "5xx"} and not is_blocked(result)


class _HostGate:
    """Keeps at least HOST_GAP_S between request starts to one host."""

    def __init__(self, gap: float) -> None:
        self._gap = gap
        self._next: dict[str, float] = {}
        self._locks: dict[str, asyncio.Lock] = defaultdict(asyncio.Lock)

    async def wait(self, host: str) -> None:
        async with self._locks[host]:
            now = time.monotonic()
            at = max(now, self._next.get(host, 0.0))
            self._next[host] = at + self._gap
        if at > now:
            await asyncio.sleep(at - now)


async def _request(client: httpx.AsyncClient, method: str, url: str) -> httpx.Response:
    # GET is streamed and closed at once: only the status line matters.
    async with client.stream(method, url) as resp:
        return resp


async def _probe_one(
    client: httpx.AsyncClient, gate: _HostGate, sem: asyncio.Semaphore, url: str
) -> Result:
    host = host_of(url)
    last = Result(url, None, "error", "no attempt")
    for attempt in (1, 2):  # one retry
        for method in ("HEAD", "GET"):
            await gate.wait(host)  # outside the semaphore: a queue on one host holds no slot
            try:
                async with sem:
                    resp = await _request(client, method, url)
            except httpx.TimeoutException:
                last = Result(url, None, "timeout", "timeout")
                break
            except (httpx.HTTPError, httpx.InvalidURL) as exc:
                last = Result(url, None, "error", type(exc).__name__)
                break
            status = resp.status_code
            last = Result(url, status, classify(status))
            if method == "HEAD" and status in HEAD_REFUSED | {500, 502, 503}:
                continue  # fall back to GET
            break
        if last.kind in {"2xx", "3xx"} or is_blocked(last) or last.status in {404, 410}:
            return last
        if attempt == 1:
            await asyncio.sleep(2.0)
    return last


async def probe(urls: Sequence[str], *, concurrency: int = CONCURRENCY) -> list[Result]:
    """Probe each URL once (HEAD, GET fallback, one retry); redirects are followed (status is final)."""
    gate = _HostGate(HOST_GAP_S)
    sem = asyncio.Semaphore(concurrency)
    headers = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    async with httpx.AsyncClient(
        timeout=TIMEOUT_S, follow_redirects=True, headers=headers, max_redirects=5
    ) as client:
        return list(await asyncio.gather(*(_probe_one(client, gate, sem, u) for u in urls)))


# --- report -------------------------------------------------------------------------------------


def render(
    inv: Inventory, results: list[Result] | None, ignored: Iterable[str] = IGNORED_HOSTS
) -> str:
    hosts = inv.host_links()
    arxiv = inv.arxiv_links()
    other_hosts = {h for h in hosts if h not in ARXIV_HOSTS}
    ig = tuple(ignored)
    ignored_urls = [u for u in inv.unique_urls if is_ignored(u, ig)]
    lines = [
        "# External link probe (report only)",
        "",
        f"- markdown files scanned: {inv.files_scanned}",
        f"- total http(s) links: {inv.total_links}",
        f"- unique URLs: {len(inv.unique_urls)}",
        f"- arXiv links: {arxiv}",
        f"- non-arXiv links: {inv.total_links - arxiv}",
        f"- distinct hosts: {len(hosts)} ({len(other_hosts)} non-arXiv)",
        f"- ignored (not probed): {len(ignored_urls)} unique URLs on {', '.join(sorted(ig))}",
        "",
        "## Top hosts (links, non-arXiv)",
        "",
    ]
    top = [(h, n) for h, n in hosts.most_common() if h not in ARXIV_HOSTS][:15]
    lines += [f"- {h}: {n}" for h, n in top]
    if results is None:
        return "\n".join(lines) + "\n"

    kinds = Counter(r.kind for r in results)
    blocked = [r for r in results if is_blocked(r)]
    dead = [r for r in results if is_dead(r)]
    lines += [
        "",
        "## Probe",
        "",
        f"- probed: {len(results)} unique URLs",
        *(f"- {k}: {kinds.get(k, 0)}" for k in ("2xx", "3xx", "4xx", "5xx", "timeout", "error")),
        f"- of 4xx/5xx, rate limits and bot blocks (401/403/429/999): {len(blocked)}",
        f"- dead (4xx/5xx excluding those): {len(dead)}",
    ]
    by_host: Counter[str] = Counter(host_of(r.url) for r in blocked)
    if by_host:
        lines += ["", "### Blocked or rate-limited, by host", ""]
        lines += [f"- {h}: {n}" for h, n in by_host.most_common(10)]
    lines += ["", "## Dead links", ""]
    for r in sorted(dead, key=lambda r: r.url):
        lines.append(f"- {r.status} {r.url}")
        lines += [f"    - {name}" for name in sorted(inv.files[r.url])]
    if not dead:
        lines.append("none")
    for title, kind in (("Timeouts", "timeout"), ("Connection errors", "error")):
        sel = sorted((r for r in results if r.kind == kind), key=lambda r: r.url)
        lines += ["", f"## {title}", ""]
        lines += [f"- {r.url} ({r.detail}) in {sorted(inv.files[r.url])[0]}" for r in sel] or [
            "none"
        ]
    lines += ["", "## Blocked or rate-limited", ""]
    lines += [f"- {r.status} {r.url}" for r in sorted(blocked, key=lambda r: r.url)] or ["none"]
    return "\n".join(lines) + "\n"


def default_out() -> Path:
    return get_settings().cache_dir / "link-probe.md"


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="librarian courses check link-probe", description=(__doc__ or "").split("\n")[0]
    )
    ap.add_argument("--root", type=Path, default=None, help="courses dir (default: data/courses)")
    ap.add_argument(
        "--out", type=Path, default=None, help="report file (default: .cache/link-probe.md)"
    )
    ap.add_argument("--no-probe", action="store_true", help="count links and hosts only")
    ap.add_argument("--limit", type=int, default=None, help="probe at most N unique URLs")
    args = ap.parse_args(argv)
    root = (args.root or default_root()).resolve()
    inv = collect(root)
    results: list[Result] | None = None
    if not args.no_probe:
        urls = inv.probeable()
        if args.limit:
            urls = urls[: args.limit]
        log.info("link_probe.start", unique=len(inv.unique_urls), probing=len(urls))
        results = asyncio.run(probe(urls))
    report = render(inv, results)
    out = args.out or default_out()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report, encoding="utf-8")
    print(report)
    print(f"report written to {out}")
    return 0  # report only: never fails the build


if __name__ == "__main__":
    sys.exit(main())
