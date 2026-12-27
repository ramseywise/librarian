"""Codemap retrieval eval (issue #293): hand-written queries against a pinned, scratch code index.

    uv run --extra codemap --extra api python -m evals.run_codemap_eval \\
        --scratch DIR --checkout DIR --build --save-baseline

Free and offline: it calls `librarian.tools.codemap.api` in-process (no `codemap-api` server, no
paid call) and the embedding model `all-MiniLM-L6-v2` from the local cache.

The index is never the live one. `--scratch DIR` is where this eval keeps its own
`index.duckdb`; the runner sets `CODE_INDEX_PATH` (the `override_code_index_path` setting) and
`CODEMAP_REPOS_FILE` to it before anything from the codemap is imported, and refuses to run when the
resulting path is not inside DIR. `--checkout DIR` is a separate worktree at the pinned commit
(`git worktree add --detach DIR <commit>`); `--build` refuses a checkout at any other commit or
with local changes, so the line ranges in `golden_codemap.json` still describe what is indexed.

Methods, each scored on the same cases at depth `DEPTH`:
    name      `api.find_symbol(case.name)`: SQL substring match on the symbol name
    semantic  `api.semantic_search_symbols(case.query)`: cosine over symbol embeddings
    fused     reciprocal rank fusion (k = `RRF_K`) of the two lists above

A hit: a result in the case's repo whose `rel_path` equals an expected one and whose line range
overlaps the expected range. Metrics per method: hit rate (a hit anywhere in the top `DEPTH`) and
mean reciprocal rank of the first hit; the baseline also splits them by case category.

REPORT-ONLY: no floor is set until a baseline has been taken and reviewed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Final

from evals.review import golden_provenance

EVALS_DIR: Final = Path(__file__).parent
GOLDEN_FILE: Final = EVALS_DIR / "golden_codemap.json"
BASELINES_DIR: Final = EVALS_DIR / "baselines"
INDEX_NAME: Final = "index.duckdb"
REPOS_NAME: Final = "repos.txt"
METHODS: Final = ("name", "semantic", "fused")
DEPTH: Final = 10  # results each method may return; a hit must be among them
RRF_K: Final = 60  # reciprocal rank fusion constant (Cormack et al., the usual value)

Hit = dict[str, Any]


def load_golden(path: Path = GOLDEN_FILE) -> dict[str, Any]:
    """The golden file, checked for the fields the runner reads."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    for key in ("pinned_commit", "repo", "cases"):
        if key not in raw:
            raise ValueError(f"{path.name} has no `{key}`")
    ids = [c["id"] for c in raw["cases"]]
    if len(ids) != len(set(ids)):
        raise ValueError(f"{path.name} repeats a case id")
    for case in raw["cases"]:
        if not case.get("name") or not case.get("query") or not case.get("expected"):
            raise ValueError(f"case {case.get('id')} needs name, query and expected")
        for exp in case["expected"]:
            if not 1 <= exp["start_line"] <= exp["end_line"]:
                raise ValueError(f"case {case['id']}: bad line range {exp}")
    return raw


def rel_path_of(hit: Hit) -> str:
    """`rel_path` of a symbol row: its `file_id` is `<repo>:<rel_path>`."""
    return str(hit["file_id"]).split(":", 1)[1]


def is_hit(hit: Hit, case: dict[str, Any], repo: str) -> bool:
    """Same repo and path as an expected range, and any line in common."""
    if hit.get("repo_id") != repo:
        return False
    path = rel_path_of(hit)
    return any(
        path == e["rel_path"]
        and hit["start_line"] <= e["end_line"]
        and hit["end_line"] >= e["start_line"]
        for e in case["expected"]
    )


def rrf(lists: list[list[Hit]], k: int = RRF_K, limit: int = DEPTH) -> list[Hit]:
    """Reciprocal rank fusion: a symbol scores the sum of 1 / (k + rank) over the lists it is in."""
    scores: dict[str, float] = {}
    by_id: dict[str, Hit] = {}
    for hits in lists:
        for rank, hit in enumerate(hits, start=1):
            sid = hit["symbol_id"]
            by_id[sid] = hit
            scores[sid] = scores.get(sid, 0.0) + 1.0 / (k + rank)
    order = sorted(scores, key=lambda sid: (-scores[sid], sid))
    return [by_id[sid] for sid in order[:limit]]


def first_hit_rank(hits: list[Hit], case: dict[str, Any], repo: str) -> int | None:
    """1-based rank of the first hit in `hits`, None when there is none."""
    for rank, hit in enumerate(hits, start=1):
        if is_hit(hit, case, repo):
            return rank
    return None


def score_case(case: dict[str, Any], lists: dict[str, list[Hit]], repo: str) -> dict[str, Any]:
    ranks = {m: first_hit_rank(lists[m], case, repo) for m in METHODS}
    return {
        "id": case["id"],
        "category": case.get("category", ""),
        "name": case["name"],
        "query": case["query"],
        "first_hit_rank": ranks,
        "top": {m: [_brief(h) for h in lists[m][:3]] for m in METHODS},
    }


def _brief(hit: Hit) -> str:
    return f"{rel_path_of(hit)}:{hit['start_line']}-{hit['end_line']} {hit['name']}"


def summarise(results: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
    """Hit rate and mean reciprocal rank per method over `results`."""
    out: dict[str, dict[str, float]] = {}
    n = len(results)
    for m in METHODS:
        ranks = [r["first_hit_rank"][m] for r in results]
        hits = [r for r in ranks if r is not None]
        out[m] = {
            "hit_rate": round(len(hits) / n, 4) if n else 0.0,
            "mean_reciprocal_rank": round(sum(1 / r for r in hits) / n, 4) if n else 0.0,
        }
    return out


def by_category(results: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    cats = sorted({r["category"] for r in results})
    out: dict[str, dict[str, Any]] = {}
    for cat in cats:
        group = [r for r in results if r["category"] == cat]
        out[cat] = {"n": len(group), **summarise(group)}
    return out


def _git(checkout: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(checkout), *args],
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    return done.stdout.strip()


def check_checkout(checkout: Path, pinned: str) -> None:
    """The checkout must be at the pinned commit with no local changes."""
    head = _git(checkout, "rev-parse", "HEAD")
    if head != pinned:
        raise SystemExit(f"{checkout} is at {head[:12]}, not the pinned {pinned[:12]}")
    if _git(checkout, "status", "--porcelain"):
        raise SystemExit(f"{checkout} has local changes; the pinned index must match the commit")


def prepare_environment(scratch: Path) -> Path:
    """Point the codemap at the scratch index. Must run before `librarian.tools.codemap` loads."""
    if "librarian.tools.codemap.db" in sys.modules:
        raise RuntimeError("the codemap is already loaded; its index path is fixed")
    scratch.mkdir(parents=True, exist_ok=True)
    index = (scratch / INDEX_NAME).resolve()
    os.environ["CODE_INDEX_PATH"] = str(index)
    os.environ["CODEMAP_REPOS_FILE"] = str((scratch / REPOS_NAME).resolve())
    os.environ.setdefault("HF_HUB_OFFLINE", "1")  # the model is cached; never reach the Hub
    return index


def assert_scratch_index(scratch_index: Path) -> None:
    """Refuse to touch anything but the scratch index (never the live `.code_index.duckdb`)."""
    from librarian.config import get_settings

    settings = get_settings()
    used = settings.code_index_path.resolve()
    if used != scratch_index:
        raise SystemExit(f"code index path is {used}, not the scratch index {scratch_index}")
    live = (settings.state_dir or settings.root) / ".code_index.duckdb"
    if used == live.resolve():
        raise SystemExit("refusing to use the live code index")


def build_index(scratch: Path, checkout: Path, repo: str) -> dict[str, Any]:
    """Index `checkout` (as repo id `repo`) into the scratch index, from nothing."""
    from librarian.tools.codemap import indexer

    index = scratch / INDEX_NAME
    for suffix in ("", ".wal"):
        Path(f"{index}{suffix}").unlink(missing_ok=True)
    (scratch / REPOS_NAME).write_text(f"{checkout.resolve()} {repo}\n", encoding="utf-8")
    return indexer.run(force=True)


def index_facts(repo: str) -> dict[str, Any]:
    """What the scratch index holds: indexed commit, dirty flag, symbol and embedding counts."""
    from librarian.tools.codemap import db, symbol_embeddings

    con = db.get_con(read_only=True)
    try:
        row = con.execute(
            "SELECT indexed_commit, indexed_dirty FROM repos WHERE repo_id = ?", [repo]
        ).fetchone()
        if row is None:
            raise SystemExit(f"the scratch index has no repo `{repo}`; run with --build")
        symbols = con.execute("SELECT count(*) FROM symbols").fetchone()
        embedded = (
            con.execute("SELECT count(*) FROM symbol_embeddings").fetchone()
            if symbol_embeddings._table_exists(con)
            else (0,)
        )
        repos = [r[0] for r in con.execute("SELECT repo_id FROM repos").fetchall()]
    finally:
        con.close()
    return {
        "indexed_commit": row[0],
        "indexed_dirty": row[1],
        "n_symbols": symbols[0] if symbols else 0,
        "n_embedded": embedded[0] if embedded else 0,
        "repos": repos,
        "model": symbol_embeddings.MODEL_NAME,
    }


def run_cases(golden: dict[str, Any]) -> list[dict[str, Any]]:
    """Every case through the three methods, in-process."""
    from librarian.tools.codemap import api

    repo = golden["repo"]
    results = []
    for case in golden["cases"]:
        by_name = api.find_symbol(case["name"], repo, DEPTH)
        semantic = api.semantic_search_symbols(case["query"], repo, DEPTH)
        lists = {"name": by_name, "semantic": semantic, "fused": rrf([by_name, semantic])}
        results.append(score_case(case, lists, repo))
    return results


def verify_ranges(golden: dict[str, Any], checkout: Path) -> list[str]:
    """Problems found when each expected range is laid on the checkout's file; [] when clean.

    A range must lie inside the file, start on a `def`/`class` line and end on a non-blank line.
    (Reading the lines to judge them is still the author's job; this catches drift.)
    """
    problems = []
    for case in golden["cases"]:
        for e in case["expected"]:
            path = checkout / e["rel_path"]
            if not path.is_file():
                problems.append(f"{case['id']}: no file {e['rel_path']}")
                continue
            lines = path.read_text(encoding="utf-8").splitlines()
            if e["end_line"] > len(lines):
                problems.append(f"{case['id']}: {e['rel_path']} has {len(lines)} lines")
                continue
            first = lines[e["start_line"] - 1].lstrip()
            if not first.startswith(("def ", "class ", "async def ", "@")):
                problems.append(f"{case['id']}: line {e['start_line']} is `{first[:40]}`")
            if not lines[e["end_line"] - 1].strip():
                problems.append(f"{case['id']}: line {e['end_line']} is blank")
    return problems


def render(summary: dict[str, dict[str, float]], cats: dict[str, dict[str, Any]], n: int) -> str:
    lines = [f"codemap eval: {n} cases, depth {DEPTH}", f"{'method':<10}{'hit rate':>10}{'MRR':>8}"]
    for m in METHODS:
        s = summary[m]
        lines.append(f"{m:<10}{s['hit_rate']:>10.3f}{s['mean_reciprocal_rank']:>8.3f}")
    for cat, group in cats.items():
        parts = ", ".join(f"{m} {group[m]['hit_rate']:.3f}" for m in METHODS)
        lines.append(f"  {cat} (n={group['n']}): {parts}")
    return "\n".join(lines)


def save_baseline(
    golden: dict[str, Any],
    results: list[dict[str, Any]],
    summary: dict[str, dict[str, float]],
    cats: dict[str, dict[str, Any]],
    facts: dict[str, Any],
    directory: Path = BASELINES_DIR,
) -> Path:
    ts = datetime.now(tz=UTC).strftime("%Y-%m-%dT%H-%M-%SZ")
    path = directory / f"codemap-{ts}.json"
    payload = {
        "timestamp": ts,
        "mode": "codemap",
        "dataset": GOLDEN_FILE.name,
        "golden_set_hash": hashlib.sha256(GOLDEN_FILE.read_bytes()).hexdigest(),
        **golden_provenance(GOLDEN_FILE),
        "pinned_commit": golden["pinned_commit"],
        "depth": DEPTH,
        "rrf_k": RRF_K,
        "embedding_model_id": facts["model"],
        "n_symbols": facts["n_symbols"],
        "n_embedded": facts["n_embedded"],
        "n_entries": len(results),
        "hit_rate": {m: summary[m]["hit_rate"] for m in METHODS},
        "mean_reciprocal_rank": {m: summary[m]["mean_reciprocal_rank"] for m in METHODS},
        "by_category": cats,
        "results": results,
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="evals.run_codemap_eval", description=__doc__.split("\n")[0])
    ap.add_argument("--scratch", type=Path, required=True, help="directory for the scratch index")
    ap.add_argument("--checkout", type=Path, help="worktree at the pinned commit (for --build)")
    ap.add_argument("--build", action="store_true", help="rebuild the scratch index first")
    ap.add_argument("--verify-ranges", action="store_true", help="check ranges against --checkout")
    ap.add_argument("--save-baseline", action="store_true", help="write evals/baselines/codemap-*")
    ap.add_argument("--verbose", action="store_true", help="list every case that missed")
    args = ap.parse_args(argv)

    golden = load_golden()
    pinned = golden["pinned_commit"]
    if args.verify_ranges:
        if not args.checkout:
            ap.error("--verify-ranges needs --checkout")
        check_checkout(args.checkout, pinned)
        problems = verify_ranges(golden, args.checkout)
        print("\n".join(problems) or f"all {len(golden['cases'])} cases' ranges lie on defs")
        return 1 if problems else 0

    index = prepare_environment(args.scratch)
    assert_scratch_index(index)
    if args.build:
        if not args.checkout:
            ap.error("--build needs --checkout")
        check_checkout(args.checkout, pinned)
        print(build_index(args.scratch, args.checkout, golden["repo"]))
    elif not index.is_file():
        raise SystemExit(f"no scratch index at {index}; run with --build --checkout DIR")

    facts = index_facts(golden["repo"])
    if facts["indexed_commit"] != pinned or facts["indexed_dirty"]:
        raise SystemExit(f"scratch index is at {facts['indexed_commit']}, not the pinned {pinned}")
    if facts["repos"] != [golden["repo"]]:
        raise SystemExit(f"scratch index holds {facts['repos']}; it must hold only the one repo")
    if facts["n_embedded"] != facts["n_symbols"]:
        raise SystemExit("symbols lack embeddings; install --extra codemap --extra api, rebuild")

    results = run_cases(golden)
    summary, cats = summarise(results), by_category(results)
    print(render(summary, cats, len(results)))
    if args.verbose:
        for r in results:
            missed = [m for m in METHODS if r["first_hit_rank"][m] is None]
            if missed:
                print(f"  miss {r['id']}: {', '.join(missed)}")
    if args.save_baseline:
        print(f"saved {save_baseline(golden, results, summary, cats, facts)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
