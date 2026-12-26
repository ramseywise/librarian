"""Verify that the relative links in the public lessons resolve.

    librarian courses check links [--root DIR]

Walks every markdown file under data/courses/ that git would track (the gitignored ones are local
and skipped), strips fenced code blocks so illustrative links are not checked, and reports each
relative link whose target is not on disk. The anchor part of a link is not checked.

- A figure under `assets/sources/` that lives only in the private overlay counts as present. With
  no overlay at all (a clean checkout: CI, a deployment), a link into an `assets/` folder cannot
  be checked and is not an error, the way a library link is not.
- A built deck (`slides/<name>.pptx` or `.pdf`, gitignored) counts as present when a tracked spec
  in that `slides/` folder (`deck.yaml`, or `lectures/<NN-slug>.yaml`) builds it: `make slides`
  and the host rebuild it from the spec.
- A `sources/...` link into the PDF library resolves through `librarian.courses.sources`. When
  COURSE_SOURCES_DIR is missing or serving is off, such a link is not an error: the library is a
  sibling checkout that CI and a deployment do not have.
- Links from public lessons into `data/courses/private/` are a blocker in `librarian.wiki.course_leaks`
  (`librarian wiki check`), so they are skipped here and never named.

Exit 1 when any link is broken.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from collections.abc import Sequence
from pathlib import Path
from urllib.parse import unquote

from librarian.courses import overlay, sources
from librarian.courses.checks.common import default_root, git_ignored, public_files, rel
from librarian.wiki.course_leaks import reaches_private

SKIP_PREFIXES = ("/oss/", "/use-these-docs", "/langsmith/", "~/", "/guides/")
_SCHEME_RE = re.compile(r"^[a-z][a-z0-9+.-]*:", re.I)
# The path part of a link; a trailing #anchor is allowed (the file is checked, not the anchor)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)#]+)(?:#[^)]*)?\)")
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)


DECK_SUFFIXES = (".pptx", ".pdf")
# deck.yaml's `output:` key, read from the head of the spec the way deck_stamp.py reads it.
_OUTPUT_RE = re.compile(r"^\s+output:\s*['\"]?([^'\"#\n]+?)['\"]?\s*(?:#.*)?$", re.M)


def _lesson_id(path: Path, root: Path) -> str:
    return rel(path, root).removesuffix(".md")


def deck_output(spec: Path) -> Path:
    """Where build_deck.py writes this spec's .pptx: `deck.output`, else <module>.pptx, or a
    lecture's own name. Same rule as `librarian.tools.slides.deck_stamp.pptx_for`, which this
    layer may not import (tools sits above courses); a test holds the two together."""
    head = spec.read_text(encoding="utf-8").split("\nparts:", 1)[0]
    match = _OUTPUT_RE.search(head)
    lecture = spec.parent.name == "lectures"
    default = f"{spec.stem}.pptx" if lecture else f"{spec.parent.parent.name}.pptx"
    return spec.parent / (match.group(1) if match else default)


def is_built_deck(target: Path) -> bool:
    """Whether `target` is a .pptx or .pdf that a tracked deck spec beside it builds."""
    if target.suffix not in DECK_SUFFIXES:
        return False
    folder = target.parent
    if folder.name == "lectures":
        specs = sorted(folder.glob("*.yaml"))
    elif folder.name == "slides":
        specs = [folder / "deck.yaml"]
    else:
        return False
    stem = target.with_suffix("").name
    return any(spec.is_file() and deck_output(spec).with_suffix("").name == stem for spec in specs)


def _overlay_unverifiable(target: Path, root: Path) -> bool:
    """A link into an `assets/` folder when there is no private overlay to look in."""
    if (root / overlay.PRIVATE).is_dir():
        return False
    try:
        parts = Path(os.path.normpath(target)).relative_to(os.path.normpath(root)).parts
    except ValueError:
        return False
    return "assets" in parts[:-1]


def broken_links(path: Path, text: str, root: Path) -> list[str]:
    """The links in one lesson's text that do not resolve (as written). Private targets and
    unreachable `sources/` links are not reported."""
    broken: list[str] = []
    for match in LINK_RE.finditer(FENCE_RE.sub("", text)):
        link = match.group(1).strip().strip("<>")
        if not link or _SCHEME_RE.match(link) or link.startswith(SKIP_PREFIXES):
            continue
        if reaches_private(link, path, root):
            continue
        target = path.parent / unquote(link)
        if target.exists() or overlay.resolve_asset(target, root) is not None:
            continue
        if is_built_deck(target) or _overlay_unverifiable(target, root):
            continue
        # A link into the PDF library: only checkable when the library is there.
        source_rel = sources.resolve_link(_lesson_id(path, root), link)
        if source_rel is not None and sources.sources_root() is None:
            continue
        if source_rel is not None and sources.source_file(source_rel) is not None:
            continue
        broken.append(link)
    return broken


def check(root: Path) -> tuple[list[str], int]:
    """(output lines, files scanned) for every public markdown file under `root`."""
    names = [n for n in public_files(root) if n.endswith(".md")]
    ignored = git_ignored(root, names)
    lines: list[str] = []
    scanned = 0
    for name in names:
        if name in ignored:
            continue
        path = root / name
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            lines.append(f"SKIPPED: {name} -> {exc.strerror}")
            continue
        scanned += 1
        lines += [f"BROKEN: {name} -> {link}" for link in broken_links(path, text, root)]
    return lines, scanned


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="librarian courses check links", description=(__doc__ or "").split("\n")[0]
    )
    ap.add_argument("--root", type=Path, default=None, help="courses dir (default: data/courses)")
    args = ap.parse_args(argv)
    root = (args.root or default_root()).resolve()
    lines, scanned = check(root)
    broken = sum(line.startswith("BROKEN") for line in lines)
    print("\n".join(lines))
    if broken:
        print(f"{broken} broken links found in {scanned} files")
        return 1
    print(f"All links OK ({scanned} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
