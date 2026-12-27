"""Scrape web bookmarks → raw/web/

Reads URLs from:
  - raw/web/bookmarks.txt: one URL per line (# comments and blank lines ignored)
  - --url:                  single URL passed directly on the command line

Writes one markdown file per URL to raw/web/ (or --output-dir).
Idempotent: skips URLs already captured (matched by url_hash in existing frontmatter).

Usage:
    uv run librarian scrape bookmarks
    uv run librarian scrape bookmarks --url https://example.com/article
    uv run librarian scrape bookmarks --bookmarks-file raw/web/bookmarks.txt
    uv run librarian scrape bookmarks --dry-run
"""

from __future__ import annotations

import argparse
import hashlib
import re
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlparse

import httpx
import structlog
from bs4 import BeautifulSoup
from bs4.element import Tag
from dotenv import load_dotenv

from librarian.config import get_settings
from librarian.ingest.base import ScraperBase, request_with_retry, safe_client
from librarian.ingest.safe_http import HTML_MAX_BYTES

load_dotenv()
log = structlog.get_logger()

DEFAULT_OUTPUT_DIR = get_settings().raw_dir / "web"
DEFAULT_BOOKMARKS_FILE = DEFAULT_OUTPUT_DIR / "bookmarks.txt"

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; librarian-kb/1.0)"}


def _url_slug(url: str) -> str:
    parsed = urlparse(url)
    path = parsed.netloc + parsed.path
    return re.sub(r"[^a-z0-9]+", "-", path.lower()).strip("-")[:60]


def _url_hash(url: str) -> str:
    return hashlib.sha1(url.encode()).hexdigest()[:8]


def _already_captured(url: str, output_dir: Path) -> bool:
    url_id = _url_hash(url)
    for md_file in output_dir.glob("*.md"):
        try:
            if f"url_hash: {url_id}" in md_file.read_text(encoding="utf-8", errors="ignore"):
                return True
        except OSError:
            continue
    return False


_HEADINGS = ("h1", "h2", "h3", "h4")
_MIN_PARAGRAPH_CHARS = 20


def _text(elem: Tag) -> str:
    return elem.get_text(separator=" ", strip=True)


def _own_item_text(li: Tag) -> str:
    """Text of a list item without the text of lists nested inside it."""
    parts: list[str] = []
    for string in li.find_all(string=True):
        nested = any(
            p is not li and p.name in ("ul", "ol") for p in string.parents if li in p.parents
        )
        if not nested and string.strip():
            parts.append(string.strip())
    return " ".join(parts)


def _table_markdown(table: Tag) -> str:
    rows: list[list[str]] = []
    for tr in table.find_all("tr"):
        cells = [_text(c).replace("|", "\\|") for c in tr.find_all(["th", "td"])]
        if any(cells):
            rows.append(cells)
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    lines = ["| " + " | ".join(r + [""] * (width - len(r))) + " |" for r in rows]
    lines.insert(1, "| " + " | ".join(["---"] * width) + " |")
    return "\n".join(lines)


def _walk(node: Tag, out: list[str]) -> None:
    """Append each content element once, in document order.

    Short-element rule: headings of any length, list items of one or more words and
    blockquotes are kept; only a `<p>` under 20 characters is dropped. A blockquote, `pre`
    or table is emitted whole, so the paragraphs inside it are not visited again.
    """
    for child in node.children:
        if not isinstance(child, Tag):
            continue
        name = child.name
        if name in _HEADINGS:
            if text := _text(child):
                out.append(f"\n## {text}\n")
        elif name == "p":
            if len(text := _text(child)) >= _MIN_PARAGRAPH_CHARS:
                out.append(text)
        elif name == "li":
            if text := _own_item_text(child):
                out.append(text)
            for nested in child.find_all(["ul", "ol"]):
                if nested.find_parent("li") is child:
                    _walk(nested, out)
        elif name == "pre":
            if text := _text(child):
                out.append(f"\n```\n{text}\n```\n")
        elif name == "blockquote":
            if text := _text(child):
                out.append(f"> {text}")
        elif name == "table":
            if table := _table_markdown(child):
                out.append(f"\n{table}\n")
        else:
            _walk(child, out)


def _extract_content(html: str) -> tuple[str, str]:
    """Return (title, cleaned_body_markdown) from raw HTML."""
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(
        [
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "aside",
            "form",
            "iframe",
            "noscript",
            "svg",
            "button",
        ]
    ):
        tag.decompose()

    title = ""
    if soup.title and soup.title.string:
        title = soup.title.string.strip()
    elif h1 := soup.find("h1"):
        title = h1.get_text(strip=True)

    main = (
        soup.find("main")
        or soup.find("article")
        or soup.find(id=re.compile(r"content|main|article|post", re.I))
        or soup.find(class_=re.compile(r"content|main|article|post|body", re.I))
        or soup.body
        or soup
    )

    paragraphs: list[str] = []
    _walk(main, paragraphs)

    body = re.sub(r"\n{3,}", "\n\n", "\n\n".join(paragraphs))
    return title, body.strip()


def scrape_url(url: str, output_dir: Path, dry_run: bool = False) -> bool:
    """Fetch one URL and write a markdown capture. Returns True if written."""
    if _already_captured(url, output_dir):
        log.debug("already_captured", url=url)
        return False

    today = datetime.now(UTC).strftime("%Y-%m-%d")

    try:
        with safe_client(headers=HEADERS, timeout=20) as client:
            resp = request_with_retry(client, "GET", url, max_bytes=HTML_MAX_BYTES)
    except httpx.HTTPError as exc:
        log.warning("fetch_failed", url=url, error=str(exc))
        return False

    if "html" not in resp.headers.get("content-type", ""):
        log.warning("not_html", url=url, content_type=resp.headers.get("content-type"))
        return False

    title, body = _extract_content(resp.text)
    if not title:
        title = urlparse(url).netloc

    slug = _url_slug(url)
    url_id = _url_hash(url)
    domain = urlparse(url).netloc.replace("www.", "")
    out_name = f"{today}-{slug}-{url_id}.md"
    out_path = output_dir / out_name

    content = f"""---
title: {title}
url: {url}
url_hash: {url_id}
domain: {domain}
date: {today}
tags: [web, reference]
summary: Captured from {domain} on {today}
sources:
  - raw/web/{out_name}
---

# {title}

> Source: {url}

{body}
"""

    if dry_run:
        print(f"[web] would write: {out_name} ({len(body):,} chars — {title[:60]})")
    else:
        out_path.write_text(content, encoding="utf-8")
        log.info("wrote_capture", file=out_name, title=title[:60], chars=len(body))

    return True


def load_bookmarks(bookmarks_file: Path) -> list[str]:
    """Read URLs from a text file, one per line. Skips blank lines and # comments."""
    if not bookmarks_file.exists():
        return []
    return [
        line.strip()
        for line in bookmarks_file.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#") and line.startswith("http")
    ]


class BookmarkScraper(ScraperBase):
    source_name = "scrape-bookmarks"
    output_dir = DEFAULT_OUTPUT_DIR

    def __init__(
        self,
        urls: list[str] | None = None,
        bookmarks_file: Path = DEFAULT_BOOKMARKS_FILE,
        output_dir: Path = DEFAULT_OUTPUT_DIR,
    ) -> None:
        self._urls = urls or []
        self._bookmarks_file = bookmarks_file
        self.output_dir = output_dir

    def run(self, dry_run: bool = False) -> list[Path]:
        if not dry_run:
            self.output_dir.mkdir(parents=True, exist_ok=True)

        urls = self._urls or load_bookmarks(self._bookmarks_file)

        if not urls:
            print(f"No URLs to scrape. Add URLs to {self._bookmarks_file} or pass --url <url>.")
            return []

        written = sum(scrape_url(u, self.output_dir, dry_run=dry_run) for u in urls)
        print(
            f"\n{'[dry-run] ' if dry_run else ''}Captured {written}/{len(urls)} URLs → {self.output_dir}"
        )
        return [self.output_dir] if written > 0 else []

    @classmethod
    def _add_args(cls, parser: argparse.ArgumentParser) -> None:
        parser.add_argument(
            "--output-dir",
            type=Path,
            default=DEFAULT_OUTPUT_DIR,
            help="Output directory (default: raw/web/)",
        )
        parser.add_argument(
            "--bookmarks-file",
            type=Path,
            default=DEFAULT_BOOKMARKS_FILE,
            help="Bookmarks file (default: raw/web/bookmarks.txt)",
        )
        parser.add_argument(
            "--url",
            action="append",
            dest="urls",
            default=[],
            metavar="URL",
            help="Single URL to capture (repeatable)",
        )

    @classmethod
    def _from_args(cls, args: argparse.Namespace) -> BookmarkScraper:
        return cls(
            urls=args.urls,
            bookmarks_file=args.bookmarks_file,
            output_dir=args.output_dir,
        )


def main(argv: list[str] | None = None) -> None:
    BookmarkScraper.cli(description="Scrape web bookmarks → raw/web/", argv=argv)


if __name__ == "__main__":
    main()
