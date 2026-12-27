"""Claim support: is each paragraph of a wiki page backed by the page's own raw sources?

    uv run librarian wiki claim-support [--pages 30] [--model M] [--dry-run]

A pilot. It takes a fixed sample of public pages (ordered by a hash of the page path), pairs
every prose paragraph with the best-matching sections of the raw files in the page's
`sources:`, and has a model score the pair: 0 unsupported, 1 partly supported, 2 supported.
The share of paragraphs scored 0 is the number; the list of them is the work queue.

The judge sees only the matched sections, not the whole source, so a paragraph whose support
sits elsewhere in the source is scored 0. Read the share as an upper bound.

Scores are cached in `data/telemetry/` by paragraph, sections, prompt and model, so a second
run pays only for what changed. The run costs money: by hand or as a job, never in CI.
Private pages are never read. Raw sources are read, never written.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import re
import sys
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import anthropic
import frontmatter
import yaml

from librarian.config import LLM_CLIENT_TIMEOUT_S, get_settings
from librarian.jobs.runner import without_session_marker
from librarian.log_config import get_logger
from librarian.wiki.pages import REPO_ROOT, TELEMETRY_DIR, WIKI_DIR, Page, _public_pages
from librarian.wiki.stats import CLAIM_SUPPORT_FILE, render_claim_support

log = get_logger(__name__)

CACHE_FILE = "claim_support_cache.jsonl"
SAMPLE_PAGES = 30
MIN_PARAGRAPH_WORDS = 12  # shorter blocks are labels and lead-ins, not claims
SECTION_WORDS = 300
TOP_SECTIONS = 2
SOURCE_SUFFIXES = {".md", ".txt"}
MAX_TOKENS = 300
WORKERS = 4
EXCERPT_CHARS = 160

JUDGE_SYSTEM = """You check a paragraph from a compiled knowledge base against excerpts of the \
source it was compiled from.

Score the paragraph:
2 = every factual claim in it is stated in or follows directly from the excerpts.
1 = some claims are supported, and at least one is not found in the excerpts.
0 = the excerpts do not support its claims, or they contradict them.

Judge only against the excerpts. A claim that is true in general but absent from the excerpts \
is not supported. Ignore wiki links, formatting and wording differences. Give the reason in one \
sentence, then the score."""

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string"},
        "score": {"type": "integer", "enum": [0, 1, 2]},
    },
    "required": ["reason", "score"],
    "additionalProperties": False,
}

_SEE_ALSO_RE = re.compile(r"^##\s+See Also\b.*", re.MULTILINE | re.DOTALL | re.IGNORECASE)
_FENCE_RE = re.compile(r"^(```|~~~).*?^\1[^\n]*$", re.MULTILINE | re.DOTALL)
_WORD_RE = re.compile(r"[a-z0-9][a-z0-9_-]+")
_STOPWORDS = frozenset(
    [
        "the",
        "and",
        "for",
        "that",
        "this",
        "with",
        "from",
        "are",
        "was",
        "were",
        "has",
        "have",
        "had",
        "not",
        "but",
        "can",
        "will",
        "its",
        "into",
        "than",
        "then",
        "them",
        "they",
        "their",
        "there",
        "which",
        "when",
        "what",
        "where",
        "who",
        "how",
        "why",
        "also",
        "such",
        "each",
        "one",
        "two",
        "more",
        "most",
        "some",
        "any",
        "all",
        "use",
        "used",
        "using",
        "between",
        "over",
        "under",
        "per",
        "via",
        "does",
        "did",
        "been",
        "being",
        "both",
        "only",
        "same",
        "other",
        "about",
        "after",
        "before",
        "because",
        "while",
        "these",
        "those",
    ]
)

Judge = Callable[[str, str], int]


class JudgeUnavailableError(RuntimeError):
    """The API refused the request itself, so no paragraph of this run can be judged."""


@dataclass(frozen=True)
class Pair:
    page: str  # posix path relative to the wiki dir
    paragraph: str
    sections: str

    def key(self, model: str) -> str:
        parts = [self.paragraph, self.sections, JUDGE_SYSTEM, model]
        return hashlib.sha256("\x1f".join(parts).encode()).hexdigest()


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _terms(text: str) -> set[str]:
    return {w for w in _WORD_RE.findall(text.lower()) if w not in _STOPWORDS}


def paragraphs(body: str) -> list[str]:
    """The prose blocks of a page body: no headings, code, tables or See Also."""
    text = _FENCE_RE.sub("", _SEE_ALSO_RE.sub("", body))
    blocks = []
    for raw in re.split(r"\n\s*\n", text):
        block = raw.strip()
        if not block or block.startswith(("#", "|", "---", "<")):
            continue
        if len(block.split()) >= MIN_PARAGRAPH_WORDS:
            blocks.append(block)
    return blocks


def sections(source: str, size: int = SECTION_WORDS) -> list[str]:
    """A source cut at blank lines into runs of about `size` words."""
    out: list[str] = []
    current: list[str] = []
    words = 0
    for block in re.split(r"\n\s*\n", source):
        block = block.strip()
        if not block:
            continue
        current.append(block)
        words += len(block.split())
        if words >= size:
            out.append("\n\n".join(current))
            current, words = [], 0
    if current:
        out.append("\n\n".join(current))
    return out


def best_sections(paragraph: str, candidates: list[str], top: int = TOP_SECTIONS) -> str:
    """The `top` candidates sharing the most distinct terms with the paragraph, in source order."""
    wanted = _terms(paragraph)
    ranked = sorted(
        range(len(candidates)), key=lambda i: (-len(wanted & _terms(candidates[i])), i)
    )[:top]
    return "\n\n[...]\n\n".join(candidates[i] for i in sorted(ranked))


def source_paths(page: Page, repo_root: Path) -> list[Path]:
    """The page's readable raw sources: text files under data/raw/ that exist."""
    try:
        listed = frontmatter.load(str(page.path)).metadata.get("sources") or []
    except (yaml.YAMLError, ValueError, OSError):
        return []
    raw_root = (repo_root / "data" / "raw").resolve()
    found = []
    for entry in listed if isinstance(listed, list) else []:
        path = (repo_root / str(entry)).resolve()
        if path.suffix in SOURCE_SUFFIXES and path.is_relative_to(raw_root) and path.is_file():
            found.append(path)
    return found


def sample_pages(wiki_dir: Path, repo_root: Path, count: int) -> list[Page]:
    """The first `count` eligible public pages by hash of path: the same pages on every run."""
    eligible = [
        p for p in _public_pages(wiki_dir) if p.scored and p.parsed and source_paths(p, repo_root)
    ]
    return sorted(eligible, key=lambda p: _digest(p.rel))[:count]


def pairs_for(page: Page, repo_root: Path) -> list[Pair]:
    candidates: list[str] = []
    for path in source_paths(page, repo_root):
        candidates += sections(path.read_text(errors="replace"))
    if not candidates:
        return []
    return [Pair(page.rel, p, best_sections(p, candidates)) for p in paragraphs(page.body)]


def read_cache(telemetry_dir: Path) -> dict[str, int]:
    path = telemetry_dir / CACHE_FILE
    if not path.exists():
        return {}
    rows = (json.loads(line) for line in path.read_text().splitlines() if line.strip())
    return {row["key"]: int(row["score"]) for row in rows}


def make_judge(client: anthropic.Anthropic, model: str) -> Judge:
    def judge(paragraph: str, excerpts: str) -> int:
        response = client.messages.create(
            model=model,
            max_tokens=MAX_TOKENS,
            system=JUDGE_SYSTEM,
            messages=[
                {
                    "role": "user",
                    "content": f"<excerpts>\n{excerpts}\n</excerpts>\n\n"
                    f"<paragraph>\n{paragraph}\n</paragraph>",
                }
            ],
            output_config={"format": {"type": "json_schema", "schema": JUDGE_SCHEMA}},
        )
        if response.stop_reason != "end_turn":
            raise ValueError(f"judge stopped with {response.stop_reason}")
        reply = "".join(b.text for b in response.content if b.type == "text")
        return int(json.loads(reply)["score"])

    return judge


SESSION_REPLY = (
    '\n\nReply with one JSON object and nothing else: {"reason": "<one sentence>", "score": 0|1|2}'
)
_REPLY_RE = re.compile(r"\{.*\}", re.DOTALL)


def make_session_judge(model: str | None) -> Judge:
    """The same judge as one headless Claude Code turn with no tools: billed to the signed-in
    Claude account, for a machine with no API credit. Slower per paragraph than the API."""
    from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, TextBlock, query

    options: dict[str, Any] = {
        "system_prompt": JUDGE_SYSTEM + SESSION_REPLY,
        "tools": [],
        "allowed_tools": [],
        "setting_sources": [],
        "permission_mode": "dontAsk",
        "max_turns": 1,
    }
    if model:
        options["model"] = model

    async def ask(prompt: str) -> str:
        text = ""
        async for message in query(prompt=prompt, options=ClaudeAgentOptions(**options)):
            if isinstance(message, AssistantMessage):
                text += "".join(b.text for b in message.content if isinstance(b, TextBlock))
        return text

    def judge(paragraph: str, excerpts: str) -> int:
        prompt = f"<excerpts>\n{excerpts}\n</excerpts>\n\n<paragraph>\n{paragraph}\n</paragraph>"
        try:
            reply = asyncio.run(ask(prompt))
        except Exception as exc:  # the SDK raises its own types for a failed or cut-off turn
            raise ValueError(f"session judge failed: {type(exc).__name__}") from exc
        match = _REPLY_RE.search(reply)
        if not match:
            raise ValueError("session judge gave no JSON")
        score = int(json.loads(match.group(0))["score"])
        if score not in (0, 1, 2):
            raise ValueError(f"session judge gave score {score}")
        return score

    return judge


def score_pairs(
    pairs: list[Pair], judge: Judge, model: str, telemetry_dir: Path
) -> tuple[dict[str, int], int, int]:
    """Scores by cache key, the number of pairs judged in this run, and the number that failed.

    Each new score is appended to the cache as it arrives, so an interrupted run keeps its work.
    """
    scores = read_cache(telemetry_dir)
    todo = {p.key(model): p for p in pairs if p.key(model) not in scores}

    stop: list[str] = []  # the first error no retry can fix (no credit, bad key, bad request)

    def one(item: tuple[str, Pair]) -> tuple[str, int | None]:
        key, pair = item
        if stop:
            return key, None
        try:
            return key, judge(pair.paragraph, pair.sections)
        except (anthropic.BadRequestError, anthropic.AuthenticationError) as exc:
            stop.append(str(getattr(exc, "message", exc))[:300])
            return key, None
        except (anthropic.APIError, ValueError, KeyError) as exc:
            log.warning("claim_support.judge_failed", page=pair.page, error=type(exc).__name__)
            return key, None

    failed = 0
    if todo:
        telemetry_dir.mkdir(parents=True, exist_ok=True)
        with (
            (telemetry_dir / CACHE_FILE).open("a") as cache,
            ThreadPoolExecutor(max_workers=WORKERS) as pool,
        ):
            for key, score in pool.map(one, todo.items()):
                if score is None:
                    failed += 1
                    continue
                scores[key] = score
                cache.write(json.dumps({"key": key, "score": score, "model": model}) + "\n")
                cache.flush()
    if stop:
        raise JudgeUnavailableError(stop[0])
    return scores, len(todo) - failed, failed


def build_report(
    pages: list[Page], pairs: list[Pair], scores: dict[str, int], model: str, today: date
) -> dict[str, Any]:
    scored = [(p, scores[p.key(model)]) for p in pairs if p.key(model) in scores]
    counts = Counter(score for _, score in scored)
    return {
        "date": today.isoformat(),
        "model": model,
        "pages": len(pages),
        "paragraphs": len(scored),
        "unscored": len(pairs) - len(scored),
        "scores": {str(s): counts.get(s, 0) for s in (0, 1, 2)},
        "unsupported_share": round(counts.get(0, 0) / len(scored), 4) if scored else 0.0,
        "unsupported": [
            {"page": p.page, "paragraph": " ".join(p.paragraph.split())[:EXCERPT_CHARS]}
            for p, score in scored
            if score == 0
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--wiki-dir", type=Path, default=WIKI_DIR)
    parser.add_argument("--telemetry-dir", type=Path, default=TELEMETRY_DIR)
    parser.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    parser.add_argument("--pages", type=int, default=SAMPLE_PAGES, help="sample size")
    parser.add_argument("--model", help="judge model (default: ANTHROPIC_MODEL)")
    parser.add_argument(
        "--judge",
        choices=("api", "session"),
        default="api",
        help="api: the Anthropic API key; session: headless Claude Code turns on the signed-in account",
    )
    parser.add_argument("--dry-run", action="store_true", help="count the pairs, call no model")
    args = parser.parse_args(argv)
    settings = get_settings()
    session = args.judge == "session"
    # The cache key carries the label, so a session score never stands in for an API score
    model = (
        f"session:{args.model or 'default'}" if session else args.model or settings.anthropic_model
    )

    pages = sample_pages(args.wiki_dir, args.repo_root, args.pages)
    pairs = [pair for page in pages for pair in pairs_for(page, args.repo_root)]
    cached = read_cache(args.telemetry_dir)
    new = sum(p.key(model) not in cached for p in pairs)
    print(f"claim-support: {len(pages)} pages, {len(pairs)} paragraphs, {new} to judge ({model})")
    if args.dry_run:
        return 0
    if new and not session and not settings.anthropic_api_key:
        print("claim-support: ANTHROPIC_API_KEY is not set", file=sys.stderr)
        return 2

    try:
        if session:
            with without_session_marker():
                scores, judged, failed = score_pairs(
                    pairs, make_session_judge(args.model), model, args.telemetry_dir
                )
        else:
            client = anthropic.Anthropic(
                api_key=settings.anthropic_api_key, timeout=LLM_CLIENT_TIMEOUT_S
            )
            scores, judged, failed = score_pairs(
                pairs, make_judge(client, model), model, args.telemetry_dir
            )
    except JudgeUnavailableError as exc:
        # Scores already judged stay in the cache; the last good report is left as it was
        print(f"claim-support: the judge is unavailable: {exc}", file=sys.stderr)
        return 2
    report = build_report(pages, pairs, scores, model, date.today())
    args.telemetry_dir.mkdir(parents=True, exist_ok=True)
    (args.telemetry_dir / CLAIM_SUPPORT_FILE).write_text(json.dumps(report, indent=2) + "\n")
    print(f"judged {judged}, failed {failed}, from cache {len(pairs) - judged - failed}")
    print(render_claim_support(report))
    by_page = Counter(row["page"] for row in report["unsupported"])
    for page, count in by_page.most_common():
        print(f"  {count:>3}  {page}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
