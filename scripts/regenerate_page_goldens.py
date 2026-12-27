"""Regenerate the goldens for the frozen pages in tests/fixtures/real_pages/.

This is the only writer of `*.golden.md` and `manifest.json` hashes. Review every golden diff by
hand before staging it. It refuses to run when `CI` is set.

    uv run python scripts/regenerate_page_goldens.py
"""

from __future__ import annotations

import gzip
import hashlib
import json
import os
import sys
from pathlib import Path

from librarian.ingest.scrape_bookmarks import _extract_content

FIXTURE_DIR = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "real_pages"
MANIFEST = FIXTURE_DIR / "manifest.json"


def read_html(entry: dict[str, str]) -> bytes:
    raw = (FIXTURE_DIR / entry["file"]).read_bytes()
    return gzip.decompress(raw) if entry["file"].endswith(".gz") else raw


def render(html: bytes) -> str:
    title, body = _extract_content(html.decode("utf-8"))
    return f"# {title}\n\n{body}\n"


def main() -> int:
    if os.environ.get("CI"):
        print("refusing to rewrite goldens in CI", file=sys.stderr)
        return 1
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for name, entry in manifest["pages"].items():
        html = read_html(entry)
        entry["sha256"] = hashlib.sha256(html).hexdigest()
        (FIXTURE_DIR / f"{name}.golden.md").write_text(render(html), encoding="utf-8")
        print(f"wrote {name}.golden.md")
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
