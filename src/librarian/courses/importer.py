"""Import learn-ai-engineering coursework → data/courses/

One course per subject directory (ai-engineering, generative-ai, data-*, programming, whose
drills/ folder is one of its modules; interviewing from its top-level practice/ — see
SUBJECT_SOURCES).
Inside a subject, each top-level directory becomes a module and every
authored .md / .mdx / .ipynb file under it becomes a lesson. Files at the subject root
land in a synthetic `00-start-here` module. Subdirectories inside a module become
sidebar sections, so the source layout survives as-is.

Conversions:
- .mdx (Nextra pages, e.g. the DAIR.AI Prompt Engineering Guide) → plain markdown.
  <Tabs>/<Tab> become labelled blocks, <Screenshot>/<Callout>/<Cards> become images,
  blockquotes and link lists; course-promo components are dropped. Code fences are
  never touched.
- .ipynb → markdown cells + fenced code cells. Outputs are dropped.
- Relative images are copied into the module's `assets/`, and links to files imported into
  any course are rewritten to the lesson they became.

Vendored upstream snapshots (`*-main`, `*-master`, hash-suffixed, nested git repos — see
learn-ai-engineering/THIRD_PARTY.md) are NOT imported. They are listed on their module as
references, as are the bulky course folders in PRACTICE_REFERENCE_ONLY. PDFs are listed as
readings, written to the private mirror (public keeps `readings_count`), and book and
paper figures (`assets/sources/`) are copied there too. Gitignored files (fetched datasets) are never imported.

practice/ mixes publishable interview material with private and uncleared third-party files,
and its .gitignore is the allowlist that separates them. programming/drills/ does the same
through the root .gitignore (nested repos, site-problem solutions, personal attempts). So
FAIL_CLOSED_SUBJECTS fail closed: no git checkout means no import (see discover), and their
ignored directories are not even listed as references.

Deck specs (`<module>/slides/deck.yaml`, `slides/lectures/*.yaml`) are mirrored too, with
their `../sources/` figure paths pointed at `../assets/sources/` and the figures copied to the
private mirror. Flashcards are not imported: `make flashcards` (tools/slides/flashcards.py)
builds each module's `_flashcards.md` from the mirrored specs. The importer never writes or
removes a `_flashcards.md`.

Practice code (non-lesson files under `<module>/practice/` and `practice/interviewing/`) is
mirrored by git history: files the sibling committed since the commit recorded in
`_mirror.json` are copied when their folder already exists here. A new practice folder is
reported, not copied, because third-party course folders live there too. Labs are the exception:
every committed file of a lab its pillar's `practice/manifest.yaml` clears (`licence: course` or a
licence THIRD_PARTY.md names; never `unrecorded`) is copied on each run (see plan_labs).

learn-ai-engineering is where coursework is written; this is its mirror. Every generated
file carries `imported_hash`, a hash of the text the importer wrote:
- unchanged since import + source changed  → rewritten
- edited in librarian (hash mismatch)      → left alone, reported as `kept_local_edit`
- source deleted or moved                  → generated copy removed (unless edited)
Files without `imported_hash` are hand-authored lessons and are never touched, except under
`--adopt REV`: a hashless file whose text is unchanged since librarian commit REV is taken
back as generated (the 2026-11-06 import stripped every hash; adopted once, from the commit of that import).

Usage:
    uv run librarian courses import
    uv run librarian courses import --dry-run
    uv run librarian courses import --subject ai-engineering
    uv run librarian courses import --source ~/workspace/learn-ai-engineering
    uv run librarian courses import --adopt REV --dry-run
    uv run librarian courses import --worktree --dry-run   # uncommitted sibling work too
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import json
import os
import re
import shutil
import subprocess
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

import structlog
import yaml

from librarian.config import get_settings
from librarian.courses import overlay
from librarian.courses.depth import depth_of, sections_of, tier_of
from librarian.ingest.gitignore import git_ignored as _git_ignored
from librarian.ingest.gitignore import matches_ignored as _matches_ignored
from librarian.ingest.scrape_claude_docs import WORKSPACE_DIR
from librarian.wiki.common import slugify

log = structlog.get_logger()

LAE = "learn-ai-engineering"
DEFAULT_SOURCE = WORKSPACE_DIR / LAE
COURSES_DIR = get_settings().courses_dir

# Subjects that don't live at learn-ai-engineering/<slug>: slug → (repo, dir in that repo).
# On 2026-11-02 interview prep moved to learn-ai-engineering/practice/, whose .gitignore admits
# only what is cleared for publication.
SUBJECT_SOURCES: dict[str, tuple[str, str]] = {
    "interviewing": (LAE, "practice/interviewing"),
}
# Git is what keeps private files out of these. programming/ joined when drills moved under it.
FAIL_CLOSED_SUBJECTS = {*SUBJECT_SOURCES, "programming"}
# Former courses: a full import removes their generated files, keeping anything edited locally.
RETIRED_SUBJECTS = ("drills",)

# slug → (title, order, summary). Order follows CURRICULUM.md Path C (broad → deep), with
# interviewing last because it is the summary layer, not the depth layer. Summaries are
# fixed here because subject READMEs open with curriculum-ordering notes, not blurbs.
SUBJECTS: dict[str, tuple[str, int, str]] = {
    "programming": (
        "Programming",
        1,
        "Python (foundations, informatics, the language for engineers), SQL and TypeScript: "
        "notes, offline exercises and solutions, plus timed drills and coding rounds.",
    ),
    "data-analytics": (
        "Data Analytics",
        2,
        "Processing data, probability and statistics, visualisation and storytelling, "
        "experimentation and causality, applied analyses, Bayesian analysis.",
    ),
    "data-science": (
        "Data Science",
        3,
        "Classical ML, deep learning, NLP, time series and recommenders.",
    ),
    "data-engineering": (
        "Data Engineering",
        4,
        "Storage and compute foundations, ingest and modelling, transform and "
        "orchestrate, warehouse, lakehouse and streaming, quality and observability, ML "
        "platform, architecture and governance.",
    ),
    "generative-ai": (
        "Generative AI",
        5,
        "LLM fundamentals, RAG, agentic foundations and frameworks, RL and alignment, "
        "observability, applications, evaluation and LLMs from scratch.",
    ),
    "ai-engineering": (
        "AI Engineering",
        6,
        "The engineering disciplines on top of models: prompt, context, harness, loop and graph, "
        "plus inference, multimodal, safety and security.",
    ),
    "interviewing": (
        "Interviewing",
        8,
        "Interview prep for AI, ML, data science and forward-deployed engineering roles.",
    ),
}

ROOT_MODULE = "00-start-here"
LESSON_EXTS = {".md", ".mdx", ".ipynb"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}
MAX_ASSET_BYTES = 2 * 1024 * 1024
# Pre-commit's check-added-large-files limit (--maxkb=1024): a bigger practice file (a dataset)
# stays in the sibling, where the lab that reads it is run.
MAX_PRACTICE_BYTES = 1024 * 1024
MAX_LESSON_CHARS = 400_000

_VENDORED_RE = re.compile(r"(-main|-master|-[0-9a-f]{7})$")
# Suffix rule exceptions. The Prompt Engineering Guide is imported on purpose so the
# Nextra copy can be deleted from learn-ai-engineering. (BayesianML-master was renamed
# to BayesianML on 2026-10-28 and no longer needs one.)
VENDORED_ALLOW = {"Prompt-Engineering-Guide-main"}
# `practice/<name>` course folders too big to read as lessons: each is a dozen or more
# notebooks and READMEs that would bury a pillar's notes in the sidebar. Listed on the module
# as references instead, like vendored snapshots. Smaller sets (McKinney, Ng ML, Mueller &
# Guido, nn-zero-to-hero, BayesianML) stay lessons.
PRACTICE_REFERENCE_ONLY = {
    "datatalks-de",
    "datatalks-mlops",
    "intro-to-nlp",
    "ng-deep-learning",
    "text-analytics-with-python",
}
# Old import targets with no module behind them (practice courses that became reference-only).
# Their images were licensed third-party material in a public repo and were deleted on 2026-11-06;
# a re-import must not bring them back.
DELETED_ASSET_MODULES = {
    "ng-s-deep-learning-nbks",
    "datatalks-mlops",
    "datatalks-data-engineering",
    "intro-to-machine-learning-in-python",
    "text-analytics-with-python",
}
SKIP_DIRS = {"node_modules", ".next", ".ipynb_checkpoints", "__pycache__", "site-packages"}
# Drill progress history (private, kept in sisyphus) — not lesson content.
SKIP_FILES = {"drill-log.md"}
DRILL_FIELDS = ("title", "track", "topic", "difficulty", "timebox_min", "units")
# Built from the local deck specs by tools/slides/flashcards.py; never planned or removed here.
FLASHCARD_FILE = "_flashcards.md"
# The sibling commit the last full import mirrored; practice code is copied from the commits since.
STATE_FILE = "_mirror.json"
DECK_GLOBS = ("slides/*.yaml", "slides/lectures/*.yaml")

# Markdown carries the hash in frontmatter, deck YAML as a leading comment.
_HASH_LINE_RE = re.compile(r"^(?:# )?imported_hash: [0-9a-f]+\n", re.MULTILINE)
# A relative image path as a YAML value: `image: ../sources/images/x.png`, `- ../x.svg`.
_YAML_IMAGE_RE = re.compile(
    r"""((?:^|[:\-])\s*["']?)((?:\.\.?/)[^\s"'#]+\.(?:png|jpe?g|gif|svg|webp))""",
    re.IGNORECASE | re.MULTILINE,
)
_TRAILING_WS_RE = re.compile(r"[ \t]+$", re.MULTILINE)
_FENCE_RE = re.compile(r"^\s*(```|~~~)")
_H1_RE = re.compile(r"^#\s+(.+?)\s*#*\s*$", re.MULTILINE)
_NUM_PREFIX_RE = re.compile(r"^(\d+)[a-z]?[-_. ]+")  # 10b- sorts right after 10-
_MD_IMAGE_RE = re.compile(r"(!\[[^\]]*\]\()([^)\s]+)((?:\s+\"[^\"]*\")?\))")
_MD_LINK_RE = re.compile(r"((?<!!)\[[^\]]*\]\()([^)\s]+)((?:\s+\"[^\"]*\")?\))")
_HTML_IMG_RE = re.compile(r"(<img\b[^>]*?\bsrc=[\"'])([^\"']+)([\"'])", re.IGNORECASE)
# `STUDENT_TOKEN = 'abc123'` — coursework notebooks carry grader tokens and emails.
# `KEY` needs a prefix (api_key, SECRET_KEY): a bare `key='sentence'` is an ordinary kwarg.
# Values opening with `<` or `[` are special tokens (oov_token="<oov>", "[CLS]"), not secrets.
_CREDENTIAL_RE = re.compile(
    r"""(\b(?:\w*(?:TOKEN|SECRET|PASSWORD|EMAIL)|\w+KEY)\s*=\s*)(['"])[^'"\n<\[][^'"\n]*\2""",
    re.IGNORECASE,
)


# ── Naming ────────────────────────────────────────────────────────────────────


def _stem(name: str) -> str:
    """Filename without extension or Nextra's `.en` locale suffix."""
    stem = Path(name).stem
    return stem[:-3] if stem.endswith(".en") else stem


def prettify(name: str) -> str:
    """`01-prompt-engineering` → `Prompt Engineering`; leaves mixed-case names alone."""
    text = _NUM_PREFIX_RE.sub("", _stem(name)) or _stem(name)
    text = re.sub(r"[-_]+", " ", text).strip()
    return text[:1].upper() + text[1:] if text.islower() else text


def _order_of(name: str) -> int | None:
    m = _NUM_PREFIX_RE.match(name)
    return int(m.group(1)) if m else None


def _dest_segment(name: str) -> str:
    return slugify(_stem(name)) or "untitled"


# ── Discovery ─────────────────────────────────────────────────────────────────


@dataclass
class Lesson:
    src: Path
    module: str  # dest module dir name
    rel_dir: tuple[str, ...]  # source dirs between module and file
    dest: Path  # relative to COURSES_DIR
    title: str = ""
    order: int = 0


@dataclass
class Module:
    name: str  # dest dir name
    src_dir: Path | None
    title: str
    order: int
    lessons: list[Lesson] = field(default_factory=list)
    readings: list[dict[str, str]] = field(default_factory=list)
    references: list[dict[str, str]] = field(default_factory=list)


def _is_vendored(path: Path) -> bool:
    if path.name in VENDORED_ALLOW:
        return False
    if _VENDORED_RE.search(path.name):
        return True
    if path.parent.name == "practice" and path.name in PRACTICE_REFERENCE_ONLY:
        return True
    return (path / ".git").exists()


def _dir_has_ignored(rel: str, ignored: set[str]) -> bool:
    """Is directory `rel` ignored, inside an ignored directory, or holding ignored files?"""
    prefix = rel.rstrip("/") + "/"
    return _matches_ignored(prefix, ignored) or any(p.startswith(prefix) for p in ignored)


def _path_ignored(source: Path, target: Path) -> bool:
    """Ask git about one path outside the subject listing (an image a lesson points at)."""
    try:
        return (
            subprocess.run(
                ["git", "-C", str(source), "check-ignore", "-q", "--", str(target)],
                capture_output=True,
            ).returncode
            == 0
        )
    except OSError:
        return False


def _is_references(lesson: Lesson) -> bool:
    """A `references.md` directly in a module: read last, after the notes it backs."""
    return not lesson.rel_dir and lesson.src.name.lower() == "references.md"


def _vendored_urls(source: Path) -> dict[str, str]:
    """Map `subject/.../dir` → upstream URL from THIRD_PARTY.md's vendored and removed tables.

    The path cell may carry a note after the path, as in "`dir-main` (gitignored)".
    """
    vendored_md = source / "THIRD_PARTY.md"
    if not vendored_md.exists():
        return {}
    urls: dict[str, str] = {}
    for m in re.finditer(r"^\|\s*`([^`]+)`[^|]*\|\s*(https?://\S+)", vendored_md.read_text(), re.M):
        urls[m.group(1).rstrip("/")] = m.group(2)
    return urls


def _meta_order(directory: Path) -> dict[str, tuple[int, str]]:
    """Nextra `_meta*.json` → {stem: (index, title)} for ordering and titles."""
    for meta in sorted(directory.glob("_meta*.json")):
        try:
            data = json.loads(meta.read_text())
        except (json.JSONDecodeError, OSError):
            continue
        out: dict[str, tuple[int, str]] = {}
        for i, (key, val) in enumerate(data.items()):
            title = val if isinstance(val, str) else (val or {}).get("title", "")
            out[key] = (i, title)
        return out
    return {}


def _file_rank(path: Path, meta: dict[str, tuple[int, str]]) -> tuple[int, int, str]:
    name = path.name.lower()
    if name == "readme.md":
        return (0, 0, name)
    if name == "curriculum.md":  # subject files are merging into READMEs; this outlives them
        return (1, 0, name)
    if (n := _order_of(path.name)) is not None:
        return (2, n, name)
    if _stem(path.name) in meta:
        return (3, meta[_stem(path.name)][0], name)
    return (4, 0, name)


def _walk(
    directory: Path, rel: tuple[str, ...]
) -> Iterator[tuple[Path, tuple[str, ...], dict[str, tuple[int, str]]]]:
    """Yield (file, rel_dirs, meta) for lesson files, depth-first, in display order."""
    try:
        entries = list(directory.iterdir())
    except OSError:
        return
    meta = _meta_order(directory)
    files = [
        p
        for p in entries
        if p.is_file() and p.suffix.lower() in LESSON_EXTS and p.name not in SKIP_FILES
    ]
    for f in sorted(files, key=lambda p: _file_rank(p, meta)):
        yield f, rel, meta
    dirs = [
        p
        for p in entries
        if p.is_dir()
        and not p.name.startswith(".")
        and not p.name.endswith("_files")
        and p.name not in SKIP_DIRS
        and not _is_vendored(p)
    ]
    for d in sorted(
        dirs, key=lambda p: (_order_of(p.name) is None, _order_of(p.name) or 0, p.name.lower())
    ):
        yield from _walk(d, (*rel, d.name))


def _collect_extras(directory: Path, source: Path, urls: dict[str, str], module: Module) -> None:
    """PDFs → readings, vendored snapshot dirs → references (recursive, skip vendored)."""
    for dp, dns, fns in os.walk(directory):
        here = Path(dp)
        keep = []
        for d in dns:
            p = here / d
            if d.startswith(".") or d in SKIP_DIRS:
                continue
            if _is_vendored(p):
                rel = str(p.relative_to(source))
                module.references.append(
                    {"title": d, "source": rel, **({"url": urls[rel]} if rel in urls else {})}
                )
                continue
            keep.append(d)
        dns[:] = sorted(keep)
        for f in sorted(fns):
            if f.lower().endswith(".pdf"):
                module.readings.append(
                    {"title": prettify(f), "source": str((here / f).relative_to(source))}
                )


def discover(source: Path, subject: str, subject_dir: Path | None = None) -> list[Module]:
    """`source` is the repo root (paths in metadata are relative to it); `subject_dir`
    defaults to `source / subject` and differs only for SUBJECT_SOURCES entries.

    Raises RuntimeError for a FAIL_CLOSED_SUBJECTS subject outside a git checkout: its
    .gitignore is what keeps private files out, so without git nothing can be told apart.
    """
    subject_dir = subject_dir or source / subject
    urls = _vendored_urls(source)
    modules: dict[str, Module] = {}

    root = Module(ROOT_MODULE, None, "Start Here", 0)
    modules[ROOT_MODULE] = root
    root_meta = _meta_order(subject_dir)
    for f in sorted(
        (
            p
            for p in subject_dir.iterdir()
            if p.is_file() and p.suffix.lower() in LESSON_EXTS and p.name not in SKIP_FILES
        ),
        key=lambda p: _file_rank(p, root_meta),
    ):
        root.lessons.append(Lesson(f, ROOT_MODULE, (), Path()))
    for f in sorted(subject_dir.glob("*.pdf")):
        root.readings.append({"title": prettify(f.name), "source": str(f.relative_to(source))})

    children = [
        p
        for p in subject_dir.iterdir()
        if p.is_dir() and not p.name.startswith(".") and p.name not in SKIP_DIRS
    ]
    for i, d in enumerate(
        sorted(
            children,
            key=lambda p: (_order_of(p.name) is None, _order_of(p.name) or 0, p.name.lower()),
        )
    ):
        if _is_vendored(d):
            rel = str(d.relative_to(source))
            root.references.append(
                {"title": d.name, "source": rel, **({"url": urls[rel]} if rel in urls else {})}
            )
            continue
        name = _dest_segment(d.name)
        mod = Module(name, d, prettify(d.name), _order_of(d.name) or 100 + i)
        for f, rel, _ in _walk(d, ()):
            mod.lessons.append(Lesson(f, name, rel, Path()))
        _collect_extras(d, source, urls, mod)
        if mod.lessons or mod.readings or mod.references:
            modules[name] = mod

    listed = _git_ignored(source, subject_dir)
    if listed is None and subject in FAIL_CLOSED_SUBJECTS:
        raise RuntimeError(f"{subject}: {source} is not a git checkout, refusing to import")
    ignored = listed or set()
    for mod in modules.values():
        mod.lessons = [
            lesson
            for lesson in mod.lessons
            if not _matches_ignored(str(lesson.src.relative_to(source)), ignored)
        ]
        mod.readings = [r for r in mod.readings if not _matches_ignored(r["source"], ignored)]
        if subject in FAIL_CLOSED_SUBJECTS:  # don't publish even the names of private directories
            mod.references = [
                r for r in mod.references if not _dir_has_ignored(r["source"], ignored)
            ]
        mod.lessons.sort(key=_is_references)  # stable: everything else keeps its walk order
        for i, lesson in enumerate(mod.lessons):
            lesson.order = i + 1
            segs = [_dest_segment(s) for s in lesson.rel_dir]
            lesson.dest = Path(subject, mod.name, *segs, f"{_dest_segment(lesson.src.name)}.md")
        _dedupe_dests(mod.lessons)
        # A lesson moved into the private mirror here stays private: a re-import must not
        # bring a public copy back just because the sibling repo still has it.
        kept = [
            lesson
            for lesson in mod.lessons
            if not (COURSES_DIR / overlay.PRIVATE / lesson.dest).exists()
        ]
        if len(kept) != len(mod.lessons):
            mod.lessons = kept
            for i, lesson in enumerate(mod.lessons):
                lesson.order = i + 1
    return [m for m in modules.values() if m.lessons or m.readings or m.references]


def _dedupe_dests(lessons: list[Lesson]) -> None:
    """`intro.md` + `intro.ipynb` in one dir would collide after slugging — suffix the later."""
    seen: set[Path] = set()
    for lesson in lessons:
        dest, n = lesson.dest, 2
        while dest in seen:
            dest = lesson.dest.with_name(f"{lesson.dest.stem}-{n}.md")
            n += 1
        lesson.dest = dest
        seen.add(dest)


# ── Conversion ────────────────────────────────────────────────────────────────


def _outside_fences(text: str) -> Iterator[tuple[str, bool]]:
    """Yield (line, in_fence) so transforms can skip code blocks."""
    in_fence = False
    for line in text.split("\n"):
        if _FENCE_RE.match(line):
            yield line, True
            in_fence = not in_fence
            continue
        yield line, in_fence


def _jsx_attr(tag: str, attr: str) -> str:
    m = re.search(rf"\b{attr}\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|\{{([^}}]*)\}})", tag)
    if not m:
        return ""
    return next(g for g in m.groups() if g is not None).strip()


def _dedent(lines: list[str]) -> list[str]:
    widths = [len(ln) - len(ln.lstrip()) for ln in lines if ln.strip()]
    cut = min(widths) if widths else 0
    return [ln[cut:] for ln in lines]


_DROP_BLOCKS = ("CoursesSection", "CoursePromo", "CourseCard", "AnnouncementBar")


def mdx_to_markdown(text: str) -> tuple[str, dict[str, str]]:
    """Convert a Nextra MDX page to plain markdown.

    Returns (markdown, image_imports) where image_imports maps an `import X from 'p'`
    binding to its path — <Screenshot src={X}> becomes `![alt](p)`.
    """
    imports: dict[str, str] = {}
    out: list[str] = []
    tabs: list[str] = []  # labels of the open <Tabs items=[...]>
    tab_idx = 0
    tab_buf: list[str] | None = None
    drop_depth = 0
    tag_buf: str | None = None  # accumulates a multi-line JSX tag

    def emit(line: str) -> None:
        (tab_buf if tab_buf is not None else out).append(line)

    text = re.sub(r"\{/\*.*?\*/\}", "", text, flags=re.S)
    for line, in_fence in _outside_fences(text):
        if in_fence:
            if drop_depth == 0:
                emit(line)
            continue
        stripped = line.strip()

        if tag_buf is not None:
            tag_buf += " " + stripped
            if not stripped.endswith(">"):
                continue
            stripped, tag_buf = tag_buf, None
        elif re.match(r"^<[A-Z][A-Za-z]*\b", stripped) and not stripped.endswith(">"):
            tag_buf = stripped
            continue

        if m := re.match(r"^import\s+(\w+)\s+from\s+['\"]([^'\"]+)['\"];?$", stripped):
            imports[m.group(1)] = m.group(2)
            continue
        if re.match(r"^(import|export)\s", stripped):
            continue

        if any(stripped.startswith(f"<{c}") for c in _DROP_BLOCKS):
            if not stripped.endswith("/>"):
                drop_depth += 1
            continue
        if any(stripped.startswith(f"</{c}") for c in _DROP_BLOCKS):
            drop_depth = max(0, drop_depth - 1)
            continue
        if drop_depth:
            continue

        # <Tab> (Nextra 2) and <Tabs.Tab> (Nextra 3) are the same thing.
        if re.match(r"^<(Tabs\.)?Tab\b", stripped):
            tab_buf = []
            continue
        if re.match(r"^</(Tabs\.)?Tab>", stripped) and tab_buf is not None:
            label = tabs[tab_idx] if tab_idx < len(tabs) else f"Option {tab_idx + 1}"
            body, tab_buf = _dedent(tab_buf), None
            out.extend([f"**{label}**", "", *body, ""])
            tab_idx += 1
            continue
        if re.match(r"^<Tabs\b", stripped):
            items = re.findall(r"['\"]([^'\"]+)['\"]", _jsx_attr(stripped, "items"))
            tabs, tab_idx = items, 0
            continue
        if re.match(r"^</Tabs>", stripped):
            tabs = []
            continue

        if stripped.startswith("<Screenshot"):
            src = _jsx_attr(stripped, "src")
            alt = _jsx_attr(stripped, "alt") or src
            path = imports.get(src, src)
            emit(f"![{alt}]({path})")
            continue
        if stripped.startswith("<Callout"):
            kind = _jsx_attr(stripped, "type") or "info"
            label = {"warning": "Warning", "error": "Caution"}.get(kind, "Note")
            emit(f"<!--callout:{label}-->")
            continue
        if stripped.startswith("</Callout"):
            _close_callout(tab_buf if tab_buf is not None else out)
            continue
        if stripped.startswith("<Card") and not stripped.startswith("<Cards"):
            title = _jsx_attr(stripped, "title") or "Link"
            href = _jsx_attr(stripped, "href")
            emit(f"- [{title}]({href})" if href else f"- {title}")
            continue
        if stripped.startswith("<iframe"):
            src = _jsx_attr(stripped, "src")
            if src:
                emit(f"▶ Video: <{src}>")
            continue
        if re.match(r"^</?[A-Z][A-Za-z]*\b[^>]*/?>$", stripped):
            continue  # any other component wrapper: keep its children, drop the tag
        emit(line)

    md = "\n".join(out)
    return re.sub(r"\n{3,}", "\n\n", md).strip() + "\n", imports


def _close_callout(buf: list[str]) -> None:
    """Prefix the lines since the callout marker with `> ` and drop promo callouts."""
    idx = next((i for i in range(len(buf) - 1, -1, -1) if buf[i].startswith("<!--callout:")), None)
    if idx is None:
        return
    label = buf[idx][len("<!--callout:") : -len("-->")]
    body = buf[idx + 1 :]
    del buf[idx:]
    if re.search(r"PROMPTING20|% off|\bpromo code\b", "\n".join(body), re.I):
        return
    buf.append(f"> **{label}:**")
    buf.extend(f"> {ln}".rstrip() for ln in body if ln.strip())
    buf.append("")


def notebook_to_markdown(raw: str) -> str:
    nb = json.loads(raw)
    lang = (
        nb.get("metadata", {}).get("language_info", {}).get("name")
        or nb.get("metadata", {}).get("kernelspec", {}).get("language")
        or "python"
    )
    parts: list[str] = []
    for cell in nb.get("cells", []):
        src = cell.get("source", "")
        src = "".join(src) if isinstance(src, list) else src
        if not src.strip():
            continue
        if cell.get("cell_type") == "markdown":
            parts.append(src.strip())
        elif cell.get("cell_type") == "code":
            parts.append(f"```{lang}\n{src.rstrip()}\n```")
    return "\n\n".join(parts) + "\n"


# A course README's own outline: `## Core ...` and `## Advanced ...` sections list the modules in
# reading order, and each `### [Module](dir/README.md)` section carries its learning objectives.
_GROUP_HEADING_RE = re.compile(r"^(core|advanced)\b", re.I)
_MODULE_LINK_RE = re.compile(r"\]\(([^/)#\s]+)/README\.md\)")
_NUMBERED_RE = re.compile(r"^\s*\d+[.)]\s+(.+)$")
_TITLE_NUMBER_RE = re.compile(r"^\d+[a-z]?\s*[—–:.-]?\s+")


def _plain_item(text: str) -> str:
    """A list item as plain text: links keep their words, emphasis and code marks go."""
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    return " ".join(re.sub(r"[*`]", "", text).split())


def _numbered_after(lines: list[str], start: int) -> list[str]:
    """The numbered list that begins at or after `start`, up to the first line that ends it."""
    items: list[str] = []
    for line in lines[start:]:
        m = _NUMBERED_RE.match(line)
        if m:
            items.append(_plain_item(m.group(1)))
        elif (items and line.strip()) or line.startswith("#"):
            break
    return items


@dataclass
class CourseOutline:
    """What a course README says about the course as a whole. Empty when it says nothing."""

    outcomes: list[str] = field(default_factory=list)
    groups: dict[str, str] = field(default_factory=dict)  # source dir name → "core" | "advanced"
    order: dict[str, int] = field(default_factory=dict)  # source dir name → 1-based reading order
    objectives: dict[str, list[str]] = field(default_factory=dict)  # source dir name → objectives


def course_outline(readme: str) -> CourseOutline:
    """Outcomes under `## Course outcomes`; groups and reading order from the module links under
    the `## Core ...` and `## Advanced ...` headings; objectives from the numbered list that
    follows "Learning objectives" in a module's `### [Title](dir/README.md)` section."""
    out = CourseOutline()
    lines = readme.splitlines()
    group = ""
    module = ""
    for i, line in enumerate(lines):
        if line.startswith("## "):
            heading = line[3:].strip()
            m = _GROUP_HEADING_RE.match(heading)
            group, module = (m.group(1).lower() if m else ""), ""
            if heading.lower() == "course outcomes":
                out.outcomes = _numbered_after(lines, i + 1)
        elif line.startswith("### "):
            m = _MODULE_LINK_RE.search(line)
            module = m.group(1) if m else ""
        elif group:
            for name in _MODULE_LINK_RE.findall(line):
                if name not in out.groups:
                    out.groups[name] = group
                    out.order[name] = len(out.order) + 1
        elif module and "learning objectives" in line.lower() and module not in out.objectives:
            out.objectives[module] = _numbered_after(lines, i + 1)
    return out


def _title_from(body: str, fallback: str) -> str:
    m = _H1_RE.search(body)
    if m:
        title = re.sub(r"[*_`]|<[^>]+>", "", m.group(1)).strip()
        if 0 < len(title) <= 120:
            return title
    return fallback


def _summary_from(body: str) -> str:
    for para in re.split(r"\n\s*\n", body):
        p = para.strip()
        if not p or p.startswith(("#", "```", "|", "!", ">", "-", "*", "<", "[")) or len(p) < 40:
            continue
        # Bare links, numbered lists, and "…as follows:" lead-ins make useless summaries.
        if re.match(r"^(\S+://\S+|\d+[.)]\s)", p) or p.rstrip().endswith(":"):
            continue
        p = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", p)
        p = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", p)
        # Code spans keep their text verbatim (`order_id` stays order_id); only
        # emphasis markers outside them are dropped.
        spans = re.split(r"(`[^`]*`)", " ".join(p.split()))
        p = "".join(
            s.strip("`") if s.startswith("`") else re.sub(r"\*+|(?<!\w)_+|_+(?!\w)", "", s)
            for s in spans
        )
        m = re.match(r"(.{40,240}?[.!?])(\s|$)", p)
        return m.group(1) if m else p[:240].rstrip() + ("…" if len(p) > 240 else "")
    return ""


# ── Link + asset rewriting ────────────────────────────────────────────────────


def _is_relative(url: str) -> bool:
    return not re.match(r"^([a-z][a-z0-9+.-]*:|#|/|<)", url, re.I)


@functools.cache
def _image_index(root: Path) -> dict[str, list[Path]]:
    """basename → image files under a module dir (vendored dirs excluded)."""
    index: dict[str, list[Path]] = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS and not _is_vendored(Path(dp) / d)]
        for f in fns:
            if Path(f).suffix.lower() in IMAGE_EXTS:
                index.setdefault(f, []).append(Path(dp) / f)
    return index


def _find_moved_image(url: str, root: Path) -> Path | None:
    """Relocate an image whose relative path broke because its page or folder moved.

    Consolidation moves pages (and their `img/` dirs) around, so `../../img/x/sky.png`
    stops resolving. Match on the longest shared path tail among same-named files.
    """
    tail = [p for p in Path(url.split("#")[0].replace("%20", " ")).parts if p not in ("..", ".")]
    if not tail:
        return None
    candidates = _image_index(root.resolve()).get(tail[-1], [])

    def shared(c: Path) -> int:
        n = 0
        for a, b in zip(reversed(c.parts), reversed(tail), strict=False):
            if a != b:
                break
            n += 1
        return n

    best = max(candidates, key=shared, default=None)
    return best if best and shared(best) >= min(2, len(tail)) else None


def _plan_image(target: Path, asset_root: Path, module_dest: Path, plan: Plan) -> Path | None:
    """Plan the copy of one image into the module's `assets/`; its public path, or None to
    leave the link as written (not an image, gitignored, too big, or a deleted module's)."""
    if target.suffix.lower() not in IMAGE_EXTS or not target.is_file():
        return None
    if plan.source and _path_ignored(plan.source, target):
        return None
    if target.stat().st_size > MAX_ASSET_BYTES:
        return None
    if module_dest.name in DELETED_ASSET_MODULES:
        return None
    try:
        rel = target.relative_to(asset_root)
    except ValueError:
        # A subject home's figures live in `<home>/sources/`, outside the module: keep the
        # `sources/...` tail so they land in `assets/sources/` and stay private.
        parts = target.parts
        rel = Path(*parts[parts.index("sources") :]) if "sources" in parts else Path(target.name)
    dest = module_dest / "assets" / Path(*[_dest_segment(p) for p in rel.parent.parts], target.name)
    # Book and paper figures, and any figure already withheld by hand (Müller & Guido, Sarkar),
    # are copied to the private mirror only; the link stays the public path, which the asset
    # route and the deck builder resolve through the overlay.
    copy_to = dest
    mirror = overlay.private_mirror(dest, COURSES_DIR)
    if mirror and (
        overlay.is_sources_asset(dest.relative_to(COURSES_DIR).parts) or mirror.exists()
    ):
        copy_to = mirror
    plan.assets[copy_to] = target
    return dest


def _rewrite_deck(text: str, deck_src: Path, deck_dest: Path, mod: Module, plan: Plan) -> str:
    """A deck spec with its relative figure paths pointed at the mirrored assets."""
    module_dest = COURSES_DIR / deck_dest.relative_to(COURSES_DIR).parts[0] / mod.name
    asset_root = mod.src_dir or deck_src.parent

    def image(m: re.Match[str]) -> str:
        url = m.group(2)
        try:
            target = (deck_src.parent / url).resolve()
        except (OSError, ValueError):
            return m.group(0)
        if not target.exists():
            target = _find_moved_image(url, asset_root)
        dest = _plan_image(target, asset_root, module_dest, plan) if target else None
        if dest is None:
            return m.group(0)
        return m.group(1) + os.path.relpath(dest, deck_dest.parent)

    return _YAML_IMAGE_RE.sub(image, text)


def _renamed_dirs(src_to_dest: dict[Path, Path]) -> dict[Path, Path]:
    """Source folder → mirror folder for every lesson folder the import renamed
    (`practice/BayesianML/week_4` → `practice/bayesianml/week-4`), so links to the folder or
    to a file in it follow the rename. Stops where the names stop matching (a subject root)."""
    dirs: dict[Path, Path] = {}
    for src, dest in src_to_dest.items():
        s, d = src.parent, (COURSES_DIR / dest).parent
        while d != COURSES_DIR and s.name and _dest_segment(s.name) == d.name:
            if s.name != d.name:
                dirs.setdefault(s, d)
            s, d = s.parent, d.parent
    return dirs


def _sibling_only(target: Path, plan: Plan) -> bool:
    """A tracked sibling file or folder the mirror never holds: one outside every subject
    (DECKS.md, scripts/papers/), inside a reference-only course folder, or a folder with no
    copy here (vendored code without a licence to mirror). Links to it are unlinked: the
    sibling's GitHub repo was deleted on 2026-12-01, so there is nowhere to point them."""
    if plan.source is None or not plan.tracked:
        return False
    try:
        rel = target.relative_to(plan.source.resolve()).as_posix()
    except ValueError:
        return False
    mirrored = _mirror_path(target, plan.source, plan.renamed_dirs)
    held = mirrored is not None and (
        not target.is_dir() or mirrored.is_dir() or mirrored in plan.lesson_dirs
    )
    if held and not set(rel.split("/")) & PRACTICE_REFERENCE_ONLY:
        return False
    return rel in plan.tracked or any(t.startswith(rel + "/") for t in plan.tracked)


def _mirror_path(
    target: Path, source: Path, renamed: dict[Path, Path] | None = None
) -> Path | None:
    """Where a non-lesson file of the sources repo sits in the mirror, or None if outside
    every subject. Below the subject root the layout is the same in both, apart from the
    lesson folders the import renamed."""
    for folder in (target, *target.parents):
        if renamed and folder in renamed:
            return renamed[folder] / target.relative_to(folder)
    best: tuple[int, Path] | None = None
    for subject in SUBJECTS:
        root = (source / SUBJECT_SOURCES.get(subject, (LAE, subject))[1]).resolve()
        if target.is_relative_to(root) and (best is None or len(root.parts) > best[0]):
            best = (len(root.parts), COURSES_DIR / subject / target.relative_to(root))
    return best[1] if best else None


def _rewrite_body(
    body: str,
    lesson: Lesson,
    image_imports: dict[str, str],
    src_to_dest: dict[Path, Path],
    module_src: Path,
    plan: Plan,
) -> str:
    lesson_dir = (COURSES_DIR / lesson.dest).parent
    module_dest = COURSES_DIR / lesson.dest.parts[0] / lesson.dest.parts[1]
    asset_root = module_src if module_src else lesson.src.parent

    def resolve(url: str) -> Path | None:
        path = url.split("#")[0].split("?")[0]
        if not path:
            return None
        try:
            target = (lesson.src.parent / unquote(path)).resolve()
        except (OSError, ValueError):
            return None
        return target if target.exists() else None

    def image(url: str) -> str:
        url = image_imports.get(url, url)
        if not _is_relative(url):
            return url
        target = resolve(url) or _find_moved_image(url, asset_root)
        dest = _plan_image(target, asset_root, module_dest, plan) if target else None
        if dest is None:
            return url
        return os.path.relpath(dest, lesson_dir).replace(" ", "%20")

    def link(url: str) -> str | None:
        """The rewritten URL, or None to drop the link and keep only its text."""
        if not _is_relative(url):
            return url
        target = resolve(url)
        anchor = "#" + url.split("#", 1)[1] if "#" in url else ""
        if target and target in src_to_dest:
            return os.path.relpath(COURSES_DIR / src_to_dest[target], lesson_dir) + anchor
        # Decks, code and folders keep their source layout here, but a subject-root README
        # moves down into 00-start-here, so its links to them need one more `../`. The
        # sources/ dir is left alone: sources.py adjusts those links when it serves them.
        if target and plan.source and "sources" not in Path(url.split("#")[0]).parts:
            if _sibling_only(target, plan):
                return None
            mirrored = _mirror_path(target, plan.source, plan.renamed_dirs)
            written = Path(os.path.normpath(lesson_dir / url.split("#")[0].split("?")[0]))
            if mirrored is not None and mirrored != written:
                return os.path.relpath(mirrored, lesson_dir) + anchor
        return url

    def _relink(m: re.Match[str]) -> str:
        new = link(m.group(2))
        if new is None:  # `[text](` → `text`
            return m.group(1)[1:-2]
        return m.group(1) + new + m.group(3)

    out: list[str] = []
    for line, in_fence in _outside_fences(body):
        if not in_fence:
            line = _MD_IMAGE_RE.sub(lambda m: m.group(1) + image(m.group(2)) + m.group(3), line)
            line = _HTML_IMG_RE.sub(lambda m: m.group(1) + image(m.group(2)) + m.group(3), line)
            line = _MD_LINK_RE.sub(_relink, line)
        out.append(line)
    return "\n".join(out)


# ── Writing ───────────────────────────────────────────────────────────────────


@dataclass
class Plan:
    files: dict[Path, str] = field(default_factory=dict)  # dest (abs) → text
    assets: dict[Path, Path] = field(default_factory=dict)  # dest (abs) → source
    source: Path | None = None  # repo the images come from, asked about ignored paths
    copies: dict[Path, Path] = field(default_factory=dict)  # practice code: dest (abs) → source
    new_dirs: set[str] = field(default_factory=set)  # practice folders with no copy here yet
    renamed_dirs: dict[Path, Path] = field(default_factory=dict)  # see _renamed_dirs
    tracked: set[str] = field(default_factory=set)  # the sibling's committed files, for links
    lesson_dirs: set[Path] = field(default_factory=set)  # mirror folders a lesson lands in


def _hash(text: str) -> str:
    return hashlib.sha256(_HASH_LINE_RE.sub("", text).encode()).hexdigest()[:16]


def _normalize_ws(text: str) -> str:
    """What the trailing-whitespace and end-of-file-fixer pre-commit hooks leave behind."""
    return _TRAILING_WS_RE.sub("", text).rstrip("\n") + "\n"


def render(meta: dict, body: str = "") -> str:
    """Frontmatter + body, with `imported_hash` covering everything else in the file."""
    head = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=1000)
    # Pre-normalized so the commit hooks leave the file (and its hash) untouched.
    text = _normalize_ws(f"---\n{head}---\n\n{body}" if body else f"---\n{head}---\n")
    digest = _hash(text)
    return text.replace("---\n", f"---\nimported_hash: {digest}\n", 1)


def render_deck(text: str) -> str:
    """A deck spec with `imported_hash` as its first line (a YAML comment)."""
    text = _normalize_ws(text)
    return f"# imported_hash: {_hash(text)}\n{text}"


def _recorded_hash(text: str) -> str | None:
    m = re.search(r"^(?:# )?imported_hash: ([0-9a-f]+)$", text, re.M)
    return m.group(1) if m else None


def _discover_all(source: Path) -> dict[str, list[Module]]:
    """Every subject that exists, selected or not: lessons link across courses."""
    found: dict[str, list[Module]] = {}
    for subject in SUBJECTS:
        subject_dir = source / SUBJECT_SOURCES.get(subject, (LAE, subject))[1]
        if subject_dir.is_dir():
            found[subject] = discover(source, subject, subject_dir)
    return found


def build_plan(source: Path, subjects: list[str], *, worktree: bool = False) -> Plan:
    """`worktree` counts the sibling's untracked (not ignored) files as tracked too."""
    plan = Plan(source=source)
    discovered = _discover_all(source)
    src_to_dest = {
        lesson.src.resolve(): lesson.dest
        for modules in discovered.values()
        for mod in modules
        for lesson in mod.lessons
    }
    plan.renamed_dirs = _renamed_dirs(src_to_dest)
    plan.lesson_dirs = {p for d in src_to_dest.values() for p in (COURSES_DIR / d).parents}
    plan.tracked = set(_git_lines(source, "ls-files") or ())
    if worktree:
        plan.tracked |= set(_git_lines(source, "ls-files", "--others", "--exclude-standard") or ())
    for subject in subjects:
        repo, rel = SUBJECT_SOURCES.get(subject, (LAE, subject))
        if subject not in discovered:
            log.warning("subject_missing", subject=subject, path=str(source / rel))
            continue
        modules = discovered[subject]
        title, order, summary = SUBJECTS[subject]
        course_readme = source / rel / "README.md"
        outline = course_outline(
            course_readme.read_text(errors="replace") if course_readme.is_file() else ""
        )
        plan.files[COURSES_DIR / subject / "_course.md"] = render(
            {
                "title": title,
                "summary": summary,
                "order": order,
                "source": f"{repo}/{rel}",
                **({"outcomes": outline.outcomes} if outline.outcomes else {}),
            }
        )
        for mod in modules:
            src_name = mod.src_dir.name if mod.src_dir else ""
            # The course README's reading order wins over the folder number.
            mod.order = outline.order.get(src_name, mod.order)
            mod_summary = ""
            readme = mod.src_dir / "README.md" if mod.src_dir else None
            if readme and readme in {lesson.src for lesson in mod.lessons}:
                mod_readme = readme.read_text(errors="replace")
                mod_summary = _summary_from(mod_readme)
                heading = _title_from(mod_readme, "")
                # A placeholder README's H1 is just the folder name; prettify beats that.
                if heading and len(heading) < 60 and heading != readme.parent.name:
                    # "02 — Probability" → "Probability": the order is the course's, not the folder's.
                    mod.title = _TITLE_NUMBER_RE.sub("", heading) or heading
            meta: dict = {"title": mod.title, "summary": mod_summary, "order": mod.order}
            if src_name in outline.groups:
                meta["group"] = outline.groups[src_name]
            if outline.objectives.get(src_name):
                meta["objectives"] = outline.objectives[src_name]
            if mod.src_dir:
                meta["source"] = f"{repo}/{mod.src_dir.relative_to(source)}"
            if mod.readings:
                # The PDF catalogue is private: public keeps the URLs and a count, and the
                # paths go to the mirror's _module.md (frontmatter `readings:` only).
                public_readings, private_readings = overlay.split_readings(mod.readings)
                if public_readings:
                    meta["readings"] = public_readings
                meta["readings_count"] = len(mod.readings)
                if private_readings:
                    plan.files[
                        COURSES_DIR / overlay.PRIVATE / subject / mod.name / "_module.md"
                    ] = render({"readings": private_readings})
            if mod.references:
                meta["references"] = mod.references
            plan.files[COURSES_DIR / subject / mod.name / "_module.md"] = render(meta)
            for lesson in mod.lessons:
                _plan_lesson(plan, lesson, mod, source, src_to_dest, repo)
            if mod.src_dir:
                for pattern in DECK_GLOBS:
                    for deck in sorted(mod.src_dir.glob(pattern)):
                        dest = COURSES_DIR / subject / mod.name / deck.relative_to(mod.src_dir)
                        text = deck.read_text(errors="replace")
                        plan.files[dest] = render_deck(_rewrite_deck(text, deck, dest, mod, plan))
    return plan


def _git_lines(repo: Path, *args: str) -> list[str] | None:
    try:
        done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    except OSError:
        return None
    return done.stdout.splitlines() if done.returncode == 0 else None


def _practice_dest(subject: str, parts: list[str]) -> Path | None:
    """Where a practice file lands: the same path, module folder lower-cased (`05-RL` → `05-rl`)."""
    if subject in SUBJECT_SOURCES:
        return COURSES_DIR / subject / Path(*parts)
    if len(parts) < 3 or parts[1] != "practice":
        return None
    return COURSES_DIR / subject / _dest_segment(parts[0]) / Path(*parts[1:])


def plan_practice(
    plan: Plan, source: Path, subjects: list[str], since: str, *, worktree: bool = False
) -> None:
    """Practice code the sibling committed since `since`: copied when its folder exists here.

    Lessons (.md, .ipynb) and images go through the lesson pass; reference-only course folders
    never come. Only committed files count, so a session still writing in the sibling leaves
    nothing half-done here. With `worktree`, the working tree counts instead: staged, modified
    and untracked (not ignored) files since `since` (the final import, 2026-12-01, which runs
    without committing in the sibling).
    """
    changed = _git_lines(
        source, "diff", "--name-only", "--diff-filter=AMR", since, *(() if worktree else ("HEAD",))
    )
    if changed is not None and worktree:
        untracked = _git_lines(source, "ls-files", "--others", "--exclude-standard")
        changed = None if untracked is None else [*changed, *untracked]
    if changed is None:
        log.warning("practice_diff_failed", since=since)
        return
    roots = {s: SUBJECT_SOURCES.get(s, (LAE, s))[1] for s in subjects}
    for rel in changed:
        subject = next((s for s, r in roots.items() if rel.startswith(r + "/")), None)
        src = source / rel
        if subject is None or not src.is_file():
            continue
        if src.suffix.lower() in LESSON_EXTS | IMAGE_EXTS:
            continue
        parts = rel[len(roots[subject]) + 1 :].split("/")
        if set(parts) & (SKIP_DIRS | PRACTICE_REFERENCE_ONLY):
            continue
        dest = _practice_dest(subject, parts)
        if dest is None:
            continue
        # The folder directly under practice/ (a lab) must already be mirrored; a file sitting
        # in practice/ itself (manifest.yaml) always is.
        depth = 1 if subject in SUBJECT_SOURCES else 3
        folder = (
            COURSES_DIR / subject / Path(*dest.relative_to(COURSES_DIR / subject).parts[:depth])
        )
        if len(parts) > depth and not folder.is_dir():
            plan.new_dirs.add(str(folder.relative_to(COURSES_DIR)))
            continue
        if src.stat().st_size > MAX_PRACTICE_BYTES:
            log.warning("practice_too_large", path=rel, bytes=src.stat().st_size)
            continue
        plan.copies[dest] = src


def _lab_entries(manifest: Path) -> list[dict]:
    """The `examples:` entries of a pillar's practice/manifest.yaml; [] when it does not parse."""
    try:
        data = yaml.safe_load(manifest.read_text())
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as e:
        log.warning("lab_manifest_unreadable", path=str(manifest), error=str(e).splitlines()[0])
        return []
    entries = data.get("examples") if isinstance(data, dict) else None
    return [e for e in entries or [] if isinstance(e, dict) and isinstance(e.get("path"), str)]


def plan_labs(plan: Plan, source: Path, subjects: list[str]) -> None:
    """Every committed file of each lab its manifest clears for publishing, folder mirrored or not.

    The manifest's `licence` is the decision a new practice folder otherwise waits for: `course`
    (written for the course) and a licence THIRD_PARTY.md names (the sibling's manifest check holds
    it to that) come; `unrecorded` never does. Lessons and images still go through the lesson pass.
    """
    for subject in subjects:
        if subject in SUBJECT_SOURCES:
            continue
        for manifest in sorted((source / subject).glob("*/practice/manifest.yaml")):
            pillar = manifest.parent.parent
            module = pillar.name
            for entry in _lab_entries(manifest):
                rel = Path(entry["path"])
                if set(rel.parts) & PRACTICE_REFERENCE_ONLY or ".." in rel.parts:
                    continue
                if str(entry.get("licence") or "unrecorded") == "unrecorded":
                    log.info("lab_not_cleared", path=f"{subject}/{module}/{rel}")
                    continue
                prefix = (pillar / rel).relative_to(source).as_posix()
                for tracked in sorted(plan.tracked):
                    if tracked != prefix and not tracked.startswith(prefix + "/"):
                        continue
                    src = source / tracked
                    parts = tracked.split("/")[1:]  # <module>/practice/...
                    if src.suffix.lower() in LESSON_EXTS | IMAGE_EXTS or set(parts) & SKIP_DIRS:
                        continue
                    if not src.is_file() or src.stat().st_size > MAX_PRACTICE_BYTES:
                        continue
                    dest = _practice_dest(subject, parts)
                    if dest is not None:
                        plan.copies[dest] = src
            dest = _practice_dest(subject, [module, "practice", "manifest.yaml"])
            if dest is not None:
                plan.copies[dest] = manifest


_MANIFEST_ENTRY_RE = re.compile(r'^  - path: "?([^"\n]+)"?$', re.MULTILINE)


def _names(folder: Path) -> set[str]:
    return set(os.listdir(folder)) if folder.is_dir() else set()


def _rewrite_manifest(text: str, pillar_dest: Path) -> str:
    """A practice manifest with its paths renamed as the mirror names them.

    The lesson pass lower-cases and slugifies (`README.md` → `readme.md`, a notebook becomes a
    `.md` lesson), so an entry names whichever of those exists here. Entries for reference-only
    course folders are dropped: those folders never come.
    """
    head, *entries = re.split(r"(?=^  - path: )", text, flags=re.MULTILINE)
    kept = [head]
    for entry in entries:
        m = _MANIFEST_ENTRY_RE.match(entry)
        if m is None:
            kept.append(entry)
            continue
        rel = Path(m.group(1))
        if set(rel.parts) & PRACTICE_REFERENCE_ONLY:
            continue
        slugged = Path(*rel.parts[:-1], f"{_dest_segment(rel.name)}{rel.suffix}")
        candidates = (rel, slugged, slugged.with_suffix(".md"))
        # Compare names exactly: a case-insensitive filesystem finds README.md as readme.md.
        found = next(
            (
                c
                for c in candidates
                if (pillar_dest / c).exists() and c.name in _names(pillar_dest / c.parent)
            ),
            rel,
        )
        kept.append(entry.replace(m.group(1), str(found), 1))
    return "".join(kept)


def adoptable(rev: str) -> set[Path]:
    """Hashless course files unchanged since librarian commit `rev` (committed and on disk)."""
    top = _git_lines(COURSES_DIR, "rev-parse", "--show-toplevel")
    if not top:
        raise SystemExit("--adopt: data/courses is not in a git checkout")
    root = Path(top[0])
    rel = str(COURSES_DIR.resolve().relative_to(root))
    at_rev = _git_lines(root, "ls-tree", "-r", "--name-only", rev, "--", rel)
    changed = _git_lines(root, "diff", "--name-only", rev, "--", rel)
    if at_rev is None or changed is None:
        raise SystemExit(f"--adopt: cannot read librarian commit {rev}")
    return {root / p for p in set(at_rev) - set(changed)}


def _plan_lesson(
    plan: Plan,
    lesson: Lesson,
    mod: Module,
    source: Path,
    src_to_dest: dict,
    repo: str = LAE,
) -> None:
    try:
        raw = lesson.src.read_text(errors="replace")
    except OSError as e:
        log.warning("lesson_unreadable", path=str(lesson.src), error=str(e))
        return
    ext = lesson.src.suffix.lower()
    imports: dict[str, str] = {}
    kind = "reading"
    drill: dict = {}
    depth: dict = {}
    provenance: dict = {}
    extra: dict = {}
    if ext == ".mdx":
        body, imports = mdx_to_markdown(raw)
    elif ext == ".ipynb":
        try:
            body = notebook_to_markdown(raw)
        except (json.JSONDecodeError, AttributeError, TypeError) as e:
            log.warning("notebook_unparseable", path=str(lesson.src), error=str(e))
            return
        kind = "notebook"
    else:
        body = raw
        if body.startswith("---\n"):  # source frontmatter is not ours to keep…
            end = body.find("\n---", 4)
            if end != -1:
                drill = _drill_meta(body[4:end])  # …except the drill schema
                depth = _depth_meta(body[4:end], lesson.src)  # …and the depth fields
                # …and where the note's claims came from
                provenance = _provenance_meta(body[4:end], lesson.src)
                extra = _extra_meta(body[4:end])  # …and units, requires, wiki
                body = body[end + 4 :].lstrip()
        if drill:
            kind = "drill"
    if len(body) > MAX_LESSON_CHARS:
        log.warning("lesson_too_large", path=str(lesson.src), chars=len(body))
        return
    body = _CREDENTIAL_RE.sub(r'\1"<redacted>"', body)

    meta_titles = _meta_order(lesson.src.parent)
    meta_title = meta_titles.get(_stem(lesson.src.name), (0, ""))[1]
    fallback = prettify(lesson.src.name)
    if lesson.src.name.lower() == "readme.md":
        fallback = "Overview"
    title = drill.pop("title", "") or meta_title or _title_from(body, fallback)
    if lesson.src.name.lower() == "references.md":  # H1s here repeat the folder's name
        title = "References"
    body = _rewrite_body(body, lesson, imports, src_to_dest, mod.src_dir or lesson.src.parent, plan)

    meta: dict = {
        "title": title,
        "summary": _summary_from(body),
        "order": lesson.order,
        "kind": kind,
    }
    if lesson.rel_dir:
        meta["section"] = " / ".join(prettify(s) for s in lesson.rel_dir)
    elif _is_references(lesson):  # own header, or it reads as part of the section above
        meta["section"] = "References"
    meta.update(drill)
    meta.update(extra)  # a superset of the drill's `wiki`
    meta.update(depth)
    meta.update(provenance)
    meta["source"] = f"{repo}/{lesson.src.relative_to(source)}"
    plan.files[COURSES_DIR / lesson.dest] = render(meta, body)


PROVENANCE_KEYS = ("origin", "sources", "confidence", "cleaned")


def _provenance_lines(head: str) -> dict:
    """The provenance keys of a frontmatter head that YAML rejects: top-level scalars and list items."""
    fm: dict = {}
    key = None
    for line in head.splitlines():
        item = re.match(r"^\s+-\s+(.*)$", line)
        if item and key == "sources":
            fm["sources"].append(item.group(1).strip().strip("\"'"))
            continue
        top = re.match(r"^([A-Za-z_]+):\s*(.*?)\s*(?:#.*)?$", line)
        if not top:
            continue
        key, value = top.group(1), top.group(2).strip("\"'")
        if key == "sources":
            fm["sources"] = []
        elif key in PROVENANCE_KEYS and value:
            fm[key] = value
    return fm


def _provenance_meta(head: str, src: Path | None = None) -> dict:
    """A note's provenance frontmatter (what it was written from, how sure, when last cleaned).

    The course's notes are authored here now, so the citations in `sources:` must survive the import.
    A head that is not valid YAML (an unquoted citation holding `: `) is read line by line instead,
    so one bad entry does not drop every citation.
    """
    try:
        fm = yaml.safe_load(head)
    except yaml.YAMLError:
        log.warning("provenance_yaml_invalid", path=str(src) if src else None)
        fm = _provenance_lines(head)
    if not isinstance(fm, dict):
        return {}
    # `- A, Title: Subtitle` loads as {"A, Title": "Subtitle"}
    if isinstance(fm.get("sources"), list):
        fm["sources"] = [
            ": ".join(f"{k}: {v}" for k, v in s.items()) if isinstance(s, dict) else s
            for s in fm["sources"]
        ]
    return {k: fm[k] for k in PROVENANCE_KEYS if fm.get(k) not in (None, "", [])}


def _depth_meta(head: str, src: Path) -> dict:
    """The tier and depth fields of a note's frontmatter (`librarian.courses.depth`), legal values only.

    An illegal value is dropped and logged: the mirror never carries a depth the catalog would
    ignore, and `librarian courses check chapters` reports it at the source.
    """
    try:
        fm = yaml.safe_load(head)
    except yaml.YAMLError:
        return {}
    if not isinstance(fm, dict):
        return {}
    out: dict = {}
    if tier_of(fm.get("tier")):
        out["tier"] = fm["tier"]
    if depth_of(fm.get("depth")):
        out["depth"] = fm["depth"]
    raw_sections = fm.get("depth_sections")
    sections = sections_of(raw_sections)
    if sections:
        out["depth_sections"] = sections
    dropped_sections = len(raw_sections) - len(sections) if isinstance(raw_sections, dict) else 0
    bad = [k for k in ("tier", "depth") if fm.get(k) is not None and k not in out]
    if bad or dropped_sections:
        log.warning(
            "lesson_depth_invalid",
            path=str(src),
            tier=repr(fm.get("tier")),
            depth=repr(fm.get("depth")),
            dropped_sections=dropped_sections,
        )
    return out


def _extra_meta(head: str) -> dict:
    """Keys any file may carry that the authored course relies on.

    `units` (interview rounds have no `track`), `requires` (prerequisite notes), `wiki` merged
    with `concepts` (explicit concept links, as for drills), and a file's own `source:` URL as
    `url`, since `source` is rewritten to the import's provenance path.
    """
    try:
        fm = yaml.safe_load(head)
    except yaml.YAMLError:
        return {}
    if not isinstance(fm, dict):
        return {}
    out: dict = {}
    if fm.get("units") not in (None, "", []):
        out["units"] = fm["units"]
    if isinstance(fm.get("requires"), list) and fm["requires"]:
        out["requires"] = [str(r) for r in fm["requires"]]
    wiki: list[str] = []
    for key in ("wiki", "concepts"):
        if isinstance(fm.get(key), list):
            wiki += [str(c) for c in fm[key] if str(c) not in wiki]
    if wiki:
        out["wiki"] = wiki
    src = fm.get("source")
    if isinstance(src, str) and src.startswith(("http://", "https://")):
        out["url"] = src
    return out


def _drill_meta(head: str) -> dict:
    """Fields of a drill's frontmatter (programming/drills/README.md) worth keeping.

    A drill is any file whose frontmatter names a `track`. Its `concepts` become `wiki`,
    the explicit concept links the courses API ranks first.
    """
    try:
        fm = yaml.safe_load(head)
    except yaml.YAMLError:
        return {}
    if not isinstance(fm, dict) or not fm.get("track"):
        return {}
    out: dict = {k: fm[k] for k in DRILL_FIELDS if fm.get(k) not in (None, "")}
    if isinstance(fm.get("concepts"), list):
        out["wiki"] = [str(c) for c in fm["concepts"]]
    return out


def _readings_only(text: str) -> bool:
    """Front matter with only a `readings:` key and an empty body: the private module overlay."""
    parts = text.split("---\n", 2)
    if len(parts) < 3 or parts[0] or parts[2].strip():
        return False
    return set(re.findall(r"^(\w+):", parts[1], re.MULTILINE)) == {"readings"}


def _owned(path: Path, text: str, adopted: set[Path], *, removing: bool = False) -> bool:
    """Generated and not edited since: its hash matches, or it is adopted (hashless, untouched).

    An adopted lesson must name its sibling source. An adopted deck may be rewritten but never
    removed: decks without a hash may have been authored here with no sibling copy. A private
    `_module.md` holding only the generated `readings:` list is ours whatever its hash (it is
    gitignored, so `--adopt` cannot see it).
    """
    recorded = _recorded_hash(text)
    if recorded is not None:
        return _hash(text) == recorded
    if (
        path.name == "_module.md"
        and _readings_only(text)
        and overlay.private_mirror(path, COURSES_DIR) is None
    ):
        return not removing
    if path not in adopted:
        return False
    if path.suffix == ".yaml":
        return not removing
    return f"source: {LAE}/" in text[:2000]


def apply(
    plan: Plan, subjects: list[str], dry_run: bool, adopted: set[Path] | None = None
) -> dict[str, int]:
    adopted = {p.resolve() for p in adopted or set()}
    stats: dict[str, int] = dict.fromkeys(
        ("created", "updated", "unchanged", "kept_local_edit", "removed", "assets", "copied"), 0
    )
    for dest, text in plan.files.items():
        if not dest.exists():
            stats["created"] += 1
        else:
            current = dest.read_text()
            hook_rewritten = _normalize_ws(_HASH_LINE_RE.sub("", current)) == _HASH_LINE_RE.sub(
                "", text
            )
            if not _owned(dest.resolve(), current, adopted) and not hook_rewritten:
                stats["kept_local_edit"] += 1
                log.info("kept_local_edit", path=str(dest.relative_to(COURSES_DIR)))
                continue
            if current == text:
                stats["unchanged"] += 1
                continue
            stats["updated"] += 1
            log.debug("updated", path=str(dest.relative_to(COURSES_DIR)))
        if not dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text)

    for dest, src in plan.assets.items():
        # A figure is replaced only when the sibling's copy is newer: one re-encoded or
        # cropped here keeps its local version.
        if dest.exists() and (
            dest.stat().st_size == src.stat().st_size or dest.stat().st_mtime >= src.stat().st_mtime
        ):
            continue
        stats["assets"] += 1
        if not dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)

    for dest, src in plan.copies.items():
        data = src.read_bytes()
        if dest.name == "manifest.yaml":
            data = _rewrite_manifest(data.decode(), dest.parent.parent).encode()
        if dest.exists() and dest.read_bytes() == data:
            continue
        stats["copied"] += 1
        log.info("practice_copied", path=str(dest.relative_to(COURSES_DIR)))
        if not dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
    for folder in sorted(plan.new_dirs):
        log.info("practice_folder_not_mirrored", path=folder)

    # Generated files whose source vanished (moved or deleted during consolidation).
    for subject in subjects:
        subject_dir = COURSES_DIR / subject
        if not subject_dir.is_dir():
            continue
        generated = [*subject_dir.rglob("*.md"), *subject_dir.glob("*/slides/**/*.yaml")]
        for path in generated:
            if path in plan.files or path.name == FLASHCARD_FILE:
                continue  # flashcards are built by tools/slides/flashcards.py, not planned here
            if not _owned(path.resolve(), path.read_text(), adopted, removing=True):
                continue  # hand-authored or locally edited — never delete
            stats["removed"] += 1
            log.info("removed_stale", path=str(path.relative_to(COURSES_DIR)))
            if not dry_run:
                path.unlink()
        if not dry_run:
            for d in sorted(subject_dir.rglob("*"), key=lambda p: len(p.parts), reverse=True):
                if d.is_dir() and d.name != "assets" and not any(d.iterdir()):
                    d.rmdir()
    return stats


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--subject", action="append", choices=sorted(SUBJECTS))
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--adopt",
        metavar="REV",
        help="treat hashless files unchanged since librarian commit REV as generated",
    )
    parser.add_argument(
        "--since",
        metavar="SHA",
        help=f"sibling commit to copy practice code from (default: {STATE_FILE})",
    )
    parser.add_argument(
        "--worktree",
        action="store_true",
        help="read the sibling's working tree (staged, modified, untracked), not only commits",
    )
    args = parser.parse_args(argv)

    source = args.source.expanduser().resolve()
    subjects = args.subject or list(SUBJECTS)
    if not source.is_dir():
        parser.error(f"source not found: {source}")
    state_path = COURSES_DIR / STATE_FILE
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    since = args.since or state.get("source_commit")
    head = (_git_lines(source, "rev-parse", "HEAD") or [""])[0]
    plan = build_plan(source, subjects, worktree=args.worktree)
    plan_labs(plan, source, subjects)
    if since:
        plan_practice(plan, source, subjects, since, worktree=args.worktree)
    else:
        log.warning("practice_skipped", reason=f"no --since and no {STATE_FILE}")
    adopted = adoptable(args.adopt) if args.adopt else set()
    # Only a full import retires old courses, so `--subject x` keeps touching just x.
    stats = apply(
        plan, [*subjects, *(RETIRED_SUBJECTS if not args.subject else ())], args.dry_run, adopted
    )
    # The recorded commit moves only on a full run, or a later full run would skip the practice
    # code of the subjects left out.
    if not args.dry_run and not args.subject and head:
        state = {"source_commit": head, **({"worktree": True} if args.worktree else {})}
        state_path.write_text(json.dumps(state, indent=2) + "\n")
    log.info(
        "import_courses_done",
        dry_run=args.dry_run,
        subjects=len(subjects),
        source_commit=head[:8],
        new_practice_folders=len(plan.new_dirs),
        **stats,
    )


if __name__ == "__main__":
    main()
