"""Eval runner: retrieval grader + answer grader over the golden dataset.

Usage:
    uv run python evals/run_eval.py           # oracle mode (default, gates floors)
    uv run python evals/run_eval.py --live    # live retrieval (report-only)

Two modes:

*Oracle* (default): simulates retrieval by returning the expected source pages
in rank-1 position and uses the expected answer as the candidate answer.  This
produces a 1.0 baseline that proves the grader mechanics are wired correctly,
and it gates on the regression floors (exit 1 below floor).

*Live* (`--live`): retrieval goes through the real search core
(`librarian.retrieval.search_rows` — BM25 + semantic rerank), so hit-rate and
MRR measure actual pipeline quality.  Answers stay oracle (live answer grading
needs the LLM — separate concern).  Retrieved paths are absolute; the grader's
suffix matching handles the repo-relative golden `source_pages`, so no
normalization is needed.

Live arms with a committed baseline gate against their own floors
(`LIVE_ARM_FLOORS`): `sem` is the healthy pipeline, `nofts` is the degraded
substring-fallback path taken when the fts extension is unavailable.  Both are
gated so a ranking change cannot improve one arm at the other's expense.  The
`lex` ablation remains report-only. `graph` and `multihop` are gated too.

*Agent* (`--agent`, BILLABLE): runs each query through the real chat agent
(`librarian.agent.loop.run_agent_stream`, the path the UI uses) and grades the run with
`AgentGrader` — expected source-page recall over pages read and pages cited, plus
citation grounding. `--judge` adds `LLMJudgeGrader` (one more billable call per entry)
scoring the answer against `expected_answer`. `--limit N` caps the entries run.
Report-only: no floor until a baseline has been measured.

Exit codes:
    0 — all scores at or above the applicable floors
    1 — one or more scores below floor (oracle mode, or a gated live arm)
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import sys
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

from evals import compare
from evals.forms import FORMS
from evals.graders import (
    AgentEvalReport,
    AgentGrader,
    AgentRun,
    AnswerGrader,
    EvalReport,
    GoldenEntry,
    JudgeResult,
    LLMJudgeGrader,
    RetrievalGrader,
    RetrievalResult,
    load_golden_dataset,
)
from evals.review import golden_provenance
from librarian import retrieval
from librarian.retrieval import embeddings

if TYPE_CHECKING:
    import anthropic

# ---------------------------------------------------------------------------
# Regression floors (from data/wiki/rag/rag-evaluation.md — never lower these)
# ---------------------------------------------------------------------------

HIT_RATE_FLOOR = 0.60
MRR_FLOOR = 0.40

# Per-arm live floors, derived from the committed baselines minus a tolerance for
# run-to-run noise (embedding nondeterminism, tie order). Retrieval in the `nofts`
# arm is substring matching, a different path from the healthy arm, so each arm is
# gated against its own measured baseline.
LIVE_FLOOR_TOLERANCE = 0.05

# Re-measured 2026-11-08 on the grown sets (150 entries per wiki/lesson set, 60 multihop) in a
# checkout of tracked files only (no data/wiki/private/, no gitignored lessons), which is what CI has.
# floor = measured - LIVE_FLOOR_TOLERANCE, rounded down to 0.01. Old-set measurements on the same
# checkout: sem 1.0/0.863, nofts 0.92/0.738, uniform 0.917/0.767, course 0.922/0.839.
#
# Re-measured 2026-12-25 on the same kind of checkout after the cross-encoder blend became the
# default ranking (`LIBRARIAN_RERANKER=cross-encoder-blend`): evals/baselines/live-<arm>-2026-12-25T*.json.
# A floor only moves up: it is the higher of the old floor and the new measurement minus the
# tolerance. That raises nofts, uniform and course; sem, graph and multihop keep their 2026-11-08
# floors, which now sit 0.03 to 0.05 under the measurement. The ranking without the model
# (`LIBRARIAN_RERANKER=none`: nofts 0.696/0.519, uniform 0.977/0.818, course 0.964/0.825) fails
# the nofts floors and the uniform and course MRR floors, so losing the reranker fails the gate.
#
# Same day, the reranker was cut to the first 20 candidates of 30 (`LIBRARIAN_RERANKER_CANDIDATES`)
# for search time. Measured on the working tree with 20: sem 0.991/0.884, nofts 0.765/0.645,
# uniform 0.989/0.888, course 0.971/0.866, graph 0.983/0.883, multihop 0.979/0.943. The floors
# stay where the 30-candidate baselines put them; nofts is the tight one (0.035 over on both).
# With 15 nofts scores 0.713/0.617 and with 10 0.696/0.603, both under its hit-rate floor.
LIVE_ARM_FLOORS: dict[str, dict[str, float]] = {
    # evals/baselines/live-sem-2026-11-08T12-42-36Z.json — hit 0.993, MRR 0.903. The 50 old entries
    # are hub-biased (89% of answers in the top decile of pages by backlinks); the 90 added are a
    # domain-stratified random sample, so this set judges ranking better than the old one but
    # `uniform` stays the check on it. A ranking change must clear every arm.
    # 2026-12-25: hit 0.983, MRR 0.888 (115 positives). Floor unchanged.
    "sem": {"hit_rate": 0.94, "mrr": 0.85},
    # evals/baselines/live-nofts-2026-11-08T12-44-02Z.json — hit 0.700, MRR 0.553. Much lower than
    # the old 0.92/0.738 on the 50-entry set: the substring fallback copes badly with the sampled
    # questions, which are phrased as a user would, not in the page's words.
    # 2026-12-25: hit 0.783, MRR 0.667. The reranker reads the page text, which the substring
    # fallback's first stage does not use. Floor was 0.65/0.50.
    "nofts": {"hit_rate": 0.73, "mrr": 0.61},
    # evals/baselines/live-uniform-2026-11-08T12-45-11Z.json — hit 0.957, MRR 0.820
    # 2026-12-25: hit 0.989, MRR 0.895. Floor was 0.90/0.77.
    "uniform": {"hit_rate": 0.93, "mrr": 0.84},
    # evals/baselines/live-course-2026-11-08T12-46-20Z.json — hit 0.964, MRR 0.860
    # 2026-12-25: hit 0.971, MRR 0.884. Floor was 0.91/0.81.
    "course": {"hit_rate": 0.92, "mrr": 0.83},
    # evals/baselines/live-graph-2026-11-08T12-47-31Z.json — hit 0.993, MRR 0.903: sem plus one-hop
    # typed expansion on the same set. Equal to `sem` today (expansion appends below the ranked
    # rows), so this arm catches a change that makes expansion displace ranked results.
    # 2026-12-25: hit 0.974, MRR 0.887, one query under `sem` on hit rate. Floor unchanged.
    "graph": {"hit_rate": 0.94, "mrr": 0.85},
    # evals/baselines/live-multihop-2026-11-08T12-48-05Z.json — hit 0.983, MRR 0.950: graph
    # expansion on 60 two-page questions (24 hand-picked, 36 from a seeded sample of linked pairs).
    # 2026-12-25: hit 0.979, MRR 0.933 (47 positives). Floor unchanged.
    "multihop": {"hit_rate": 0.93, "mrr": 0.90},
}

# Arms with their own question set. These sets were written from a seeded random sample of pages
# by an agent with no access to search: `uniform` from wiki pages, `course` from lessons. The
# 2026-11-08 growth (F18) used seed 20261108 over tracked, non-private, non-tombstone, non-underscore
# pages not already a source in any set: sem = domain-stratified round robin (75 single pages + 15
# linked pairs), uniform = uniform draw (68 + 12 pairs), multihop = 36 linked pairs, course = 75
# lessons + 14 same-module pairs. Pair entries have two source_pages. Each question was written
# from reading the page(s) with no search run; ten hand-written negatives per set were added.
# The sampler is not committed; the seed and these counts are the record.
ARM_DATASETS: dict[str, str] = {
    "uniform": "golden_wiki_uniform.json",
    "course": "golden_courses.json",
    "multihop": "golden_multihop.json",
}
# Negative entries (`"negative": true`, no source_pages) are queries the corpus should not answer.
# Rule: rejected when no result's score reaches the arm's ceiling. Reported, not gated: on the
# 2026-11-08 clean-checkout measurement the top-1 scores of off-topic queries (wiki 0.51-0.68,
# lessons 0.47-0.58) overlap the weakest positives (p5 0.61-0.63, min 0.52-0.59), so a floor on
# the rejection rate would gate noise. Ceilings sit at about the 90th percentile of the off-topic
# set. Lessons are scored on their own scale. Measured 2026-11-08: rejected 0.9 (sem, uniform), 1.0 (nofts, course) of 10.
#
# Re-measured 2026-12-25 for the cross-encoder blend, whose score is the mean of the first-stage
# score and the model's relevance and so sits lower: an off-topic query now tops out at 0.13-0.33
# (one sem outlier at 0.53; lessons 0.16-0.28). Under the old ceilings (0.62, 0.58) every negative
# was rejected whatever the ranking did, which measured nothing. Still reported, not gated: the
# weakest positives overlap (p5 0.32-0.33, min 0.18-0.29; nofts p5 0.25). Rejected at these
# ceilings: 0.9 (sem, uniform, course), 1.0 (nofts) of 10. They hold for the default ranking
# only; with `LIBRARIAN_RERANKER=none` the scores are on the old scale.
NEGATIVE_SCORE_CEILING: dict[str, float] = {"sem": 0.31, "course": 0.25}

# Lessons are a separate corpus, reached only through this search domain.
ARM_DOMAINS: dict[str, str] = {"course": "course"}


# ---------------------------------------------------------------------------
# Oracle simulation helpers
# ---------------------------------------------------------------------------


def _oracle_retrieval(entry: GoldenEntry) -> list[RetrievalResult]:
    """Return expected source pages as rank-1 results (oracle baseline)."""
    return [RetrievalResult(page_path=p, score=1.0) for p in entry.source_pages]


def _oracle_answer(entry: GoldenEntry) -> str:
    """Return expected answer verbatim (oracle baseline)."""
    return entry.expected_answer


def _live_retrieval(entry: GoldenEntry, arm: str = "sem") -> list[RetrievalResult]:
    """Retrieve through the real search core (BM25 + semantic rerank)."""
    rows, _degraded = retrieval.search_rows(
        entry.query,
        domain=ARM_DOMAINS.get(arm, ""),
        limit=10,
        tool="eval",
        expand=(arm in ("graph", "multihop")),
    )
    return [RetrievalResult(page_path=row[0], score=float(row[6])) for row in rows]


def _resolve_dataset_path(dataset_path: str | None, arm: str = "sem") -> Path:
    """An explicit path, else the arm's own set, else load_golden_dataset's default."""
    if dataset_path:
        return Path(dataset_path)
    return Path(__file__).parent / ARM_DATASETS.get(arm, "golden_dataset.json")


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------


def run(
    dataset_path: str | None = None,
    *,
    verbose: bool = False,
    live: bool = False,
    arm: str = "sem",
) -> EvalReport:
    loaded = load_golden_dataset(str(_resolve_dataset_path(dataset_path, arm)))
    # Holdout entries are graded apart and never reach a floor, a form rate or a saved baseline's
    # headline numbers (issue #304): the dev numbers below are computed as if they were not there.
    entries = [e for e in loaded if e.split != "holdout"]
    holdout = [e for e in loaded if e.split == "holdout" and not e.negative]

    retrieval_grader = RetrievalGrader()
    answer_grader = AnswerGrader()

    # `lex` drops the semantic blend (BM25 only); `nofts` forces the tokenized-LIKE fallback.
    # `disabled` builds the index first, so the arm measures degraded retrieval, not a
    # degraded index.
    off = {"lex": ("embeddings",), "nofts": ("fts",)}.get(arm, ()) if live else ()
    with retrieval.disabled(*off):
        if live:
            retrieved_lists = [_live_retrieval(e, arm=arm) for e in entries]
            holdout_lists = [_live_retrieval(e, arm=arm) for e in holdout]
        else:
            retrieved_lists = [_oracle_retrieval(e) for e in entries]
            holdout_lists = [_oracle_retrieval(e) for e in holdout]

    positives = [e for e in entries if not e.negative]
    candidate_answers = [_oracle_answer(e) for e in positives]

    hit_rate, mrr, mean_recall, ret_results = retrieval_grader.grade_batch(entries, retrieved_lists)
    mean_overlap, mean_sim, ans_results = answer_grader.grade_batch(positives, candidate_answers)
    n_neg, neg_rate = (
        retrieval_grader.grade_negatives(
            entries, retrieved_lists, NEGATIVE_SCORE_CEILING.get(arm, NEGATIVE_SCORE_CEILING["sem"])
        )
        if live
        else (sum(e.negative for e in entries), None)
    )

    hold_hit, hold_mrr, _, _ = retrieval_grader.grade_batch(holdout, holdout_lists)

    report = EvalReport(
        n_holdout=len(holdout),
        holdout_hit_rate=hold_hit if holdout else None,
        holdout_mrr=hold_mrr if holdout else None,
        form_rates=_form_rates(positives, ret_results),
        hit_rate=hit_rate,
        mean_reciprocal_rank=mrr,
        mean_expected_set_recall=mean_recall,
        mean_token_overlap=mean_overlap,
        mean_semantic_similarity=mean_sim,
        retrieval_results=ret_results,
        answer_results=ans_results,
        n_entries=len(positives),
        n_negatives=n_neg,
        negative_rejection_rate=neg_rate,
    )

    if verbose:
        _print_failures(ret_results, ans_results)

    return report


def _form_rates(positives: list[GoldenEntry], ret_results: list) -> dict[str, tuple[float, int]]:
    """Hit rate and count per query form; {} when no entry has a form (report column only)."""
    if not any(e.form for e in positives):
        return {}
    hits = {r.entry_id: r.hit for r in ret_results}
    groups: dict[str, list[bool]] = {}
    for e in positives:
        groups.setdefault(e.form or "unlabelled", []).append(hits.get(e.id, False))
    order = [f for f in FORMS if f in groups] + (["unlabelled"] if "unlabelled" in groups else [])
    return {name: (sum(groups[name]) / len(groups[name]), len(groups[name])) for name in order}


def _print_failures(
    ret_results: list,
    ans_results: list,
    *,
    overlap_warn: float = 0.5,
    sim_warn: float = 0.5,
) -> None:
    miss_ret = [r for r in ret_results if not r.hit]
    if miss_ret:
        print(f"\nRetrieval misses ({len(miss_ret)}):")
        for r in miss_ret:
            print(f"  {r.entry_id}: expected {r.expected_paths}")

    low_ans = [
        r for r in ans_results if r.token_overlap < overlap_warn or r.semantic_similarity < sim_warn
    ]
    if low_ans:
        print(f"\nLow-scoring answers ({len(low_ans)}):")
        for r in low_ans:
            print(f"  {r.entry_id}: overlap={r.token_overlap:.2f} sim={r.semantic_similarity:.2f}")


def _edge_count() -> int:
    """Row count of the materialized typed-edges table."""
    con = retrieval.open_index()
    try:
        return con.execute("SELECT count(*) FROM edges").fetchone()[0]
    finally:
        con.close()


def _save_baseline(
    report: EvalReport,
    out_dir: Path,
    prefix: str = "baseline",
    *,
    arm: str | None = None,
    dataset_file: Path | None = None,
    floors: dict[str, float] | None = None,
) -> Path:
    """Persist baseline scores + run provenance as JSON for regression tracking.

    Provenance pins what the numbers were measured against — a baseline whose
    golden set, embedding model, or edge count has since changed is not
    comparable, and without the hash that drift is invisible. ``floors`` are the
    floors the run was gated on (the arm's own in live mode); report-only arms
    pass None and record null rather than a bar they were not held to.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(tz=UTC).strftime("%Y-%m-%dT%H-%M-%SZ")
    out_path = out_dir / f"{prefix}-{ts}.json"
    data = _baseline_data(
        report, ts, prefix=prefix, arm=arm, dataset_file=dataset_file, floors=floors
    )
    out_path.write_text(json.dumps(data, indent=2))
    return out_path


def _case_ranks(report: EvalReport) -> dict[str, dict[str, object]]:
    """Per-case `{id: {rank, hit}}` from the graded positives; rank is None on a miss."""
    return {
        r.entry_id: {
            "rank": round(1 / r.reciprocal_rank) if r.reciprocal_rank > 0 else None,
            "hit": r.hit,
        }
        for r in report.retrieval_results
    }


def _baseline_data(
    report: EvalReport,
    ts: str,
    *,
    prefix: str,
    arm: str | None,
    dataset_file: Path | None,
    floors: dict[str, float] | None,
) -> dict:
    live = prefix.startswith("live")
    dataset_file = dataset_file if dataset_file is not None else _resolve_dataset_path(None)
    return {
        "timestamp": ts,
        "mode": "live" if live else "oracle",
        "arm": arm if live else None,
        "dataset": dataset_file.name,
        "golden_set_hash": hashlib.sha256(dataset_file.read_bytes()).hexdigest(),
        **golden_provenance(dataset_file),  # golden_version and per-case review counts
        "embedding_model_id": embeddings.MODEL_NAME,
        "edge_count": _edge_count() if live else None,
        "n_entries": report.n_entries,
        "n_negatives": report.n_negatives,
        "negative_rejection_rate": report.negative_rejection_rate,
        "hit_rate": report.hit_rate,
        "mean_reciprocal_rank": report.mean_reciprocal_rank,
        "mean_expected_set_recall": report.mean_expected_set_recall,
        "mean_token_overlap": report.mean_token_overlap,
        "mean_semantic_similarity": report.mean_semantic_similarity,
        "floors": (
            {"hit_rate": floors["hit_rate"], "mrr": floors["mrr"]} if floors is not None else None
        ),
        # Per-case ranks: aggregates alone hide a query that flips while another flips back.
        "cases": _case_ranks(report),
        # Report-only; never compared with a floor (issue #304).
        "holdout": (
            {"n": report.n_holdout, "hit_rate": report.holdout_hit_rate, "mrr": report.holdout_mrr}
            if report.n_holdout
            else None
        ),
    }


def _report_lost_cases(
    report: EvalReport, arm: str, dataset_file: Path, floors: dict[str, float] | None
) -> None:
    """Print gained/lost case ids against the newest saved baseline of this arm (report only).

    Also appended to the GitHub job summary when running in Actions. Never changes the exit
    code: the failing rule waits for a count of how many ids flip between two clean runs.
    """
    baseline_dir = Path(__file__).parent / "baselines"
    saved = []
    for f in sorted(baseline_dir.glob(f"live-{arm}-2*.json")):
        try:
            if "cases" in json.loads(f.read_text()):
                saved.append(f)
        except (OSError, json.JSONDecodeError):
            continue
    if not saved:
        text = f"arm {arm}: no saved baseline with per-case ranks yet (run --save-baseline)"
    else:
        candidate = _baseline_data(
            report,
            "candidate",
            prefix=f"live-{arm}",
            arm=arm,
            dataset_file=dataset_file,
            floors=floors,
        )
        result = compare.compare(json.loads(saved[-1].read_text()), candidate)
        text = f"vs {saved[-1].name}\n" + compare.format_comparison(result, arm=arm)
    print(f"\nCase changes {text}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as fh:
            fh.write(f"### Case changes\n```\n{text}\n```\n")


# ---------------------------------------------------------------------------
# Agent mode (BILLABLE — every entry is a real agent run)
# ---------------------------------------------------------------------------

# Judge model: same default as the agent. Override with EVAL_JUDGE_MODEL to trade
# judge quality for cost once the judge has been calibrated against human grades.
JUDGE_MODEL = os.getenv("EVAL_JUDGE_MODEL", "claude-opus-5-5")


async def collect_agent_run(
    query: str, *, client: anthropic.AsyncAnthropic, model: str | None = None
) -> AgentRun:
    """Drive run_agent_stream to completion and collect what the grader needs.

    Consumes the same SSE events the UI does, so the eval measures the shipped path.
    Telemetry lines are tagged source="eval" so they can be filtered from chat traffic.
    """
    from librarian.agent import loop as agent

    tokens: list[str] = []
    grounding: dict[str, list[str]] = {"pages_read": [], "cited": [], "ungrounded": []}
    async for event in agent.run_agent_stream(
        query, client=client, model=model or agent.default_model(), source="eval"
    ):
        if event["type"] == "token":
            tokens.append(event["content"])
        elif event["type"] == "grounding":
            grounding = event
    return AgentRun(
        answer="".join(tokens),
        pages_read=list(grounding["pages_read"]),
        cited=list(grounding["cited"]),
        ungrounded=list(grounding["ungrounded"]),
    )


async def run_agent_eval(
    entries: list[GoldenEntry],
    *,
    client: anthropic.AsyncAnthropic,
    model: str | None = None,
    judge: LLMJudgeGrader | None = None,
) -> AgentEvalReport:
    """Run and grade the chat agent over `entries`.

    Sequential on purpose: one entry at a time keeps rate-limit behaviour and per-run
    telemetry easy to read, and the golden sets are small.

    No gating threshold: agent-mode scores have never been measured, and a floor set
    before a baseline exists is a guess. Gate it the way the live arms were gated —
    measure, commit the baseline, then set floor = baseline - tolerance.
    """
    runs = [await collect_agent_run(e.query, client=client, model=model) for e in entries]
    results, means = AgentGrader().grade_batch(entries, runs)

    judge_results: list[JudgeResult] = []
    if judge is not None:
        judge_results = [
            await judge.grade_entry(e, r.answer) for e, r in zip(entries, runs, strict=True)
        ]
    scores = [j.score for j in judge_results if j.score is not None]

    return AgentEvalReport(
        n_entries=len(entries),
        mean_read_recall=means["read_recall"],
        mean_cited_recall=means["cited_recall"],
        grounded_rate=means["grounded_rate"],
        citation_rate=means["citation_rate"],
        mean_judge_score=sum(scores) / len(scores) if scores else None,
        n_judged=len(scores),
        results=results,
        judge_results=judge_results,
    )


def _print_agent_failures(report: AgentEvalReport) -> None:
    for r in report.results:
        if r.read_recall < 1.0 or not r.grounded:
            print(
                f"  {r.entry_id}: read_recall={r.read_recall:.2f} "
                f"cited_recall={r.cited_recall:.2f} expected={r.expected_ids} "
                f"read={r.pages_read} ungrounded={r.ungrounded}"
            )
    for j in report.judge_results:
        if j.score is None or j.score <= 2:
            print(f"  {j.entry_id}: judge={j.score} — {j.rationale}")


def _save_agent_baseline(
    report: AgentEvalReport, out_dir: Path, *, dataset_file: Path, model: str
) -> Path:
    """Persist agent-mode scores + provenance. Not consumed by any gate yet."""
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(tz=UTC).strftime("%Y-%m-%dT%H-%M-%SZ")
    prefix = "agent-multihop" if "multihop" in dataset_file.stem else "agent"
    out_path = out_dir / f"{prefix}-baseline-{ts}.json"
    data = {
        "timestamp": ts,
        "mode": "agent",
        "model": model,
        "judge_model": JUDGE_MODEL if report.judge_results else None,
        "dataset": dataset_file.name,
        "golden_set_hash": hashlib.sha256(dataset_file.read_bytes()).hexdigest(),
        **golden_provenance(dataset_file),  # golden_version and per-case review counts
        "n_entries": report.n_entries,
        "mean_read_recall": report.mean_read_recall,
        "mean_cited_recall": report.mean_cited_recall,
        "grounded_rate": report.grounded_rate,
        "citation_rate": report.citation_rate,
        "mean_judge_score": report.mean_judge_score,
        "n_judged": report.n_judged,
        "per_entry": [asdict(r) for r in report.results],
        "judge": [asdict(j) for j in report.judge_results],
    }
    out_path.write_text(json.dumps(data, indent=2))
    return out_path


def _golden_line(dataset_file: Path) -> str:
    """The golden set a report was measured on: file, version, reviewed cases."""
    p = golden_provenance(dataset_file)
    return (
        f"Golden set        : {dataset_file.name} v{p['golden_version']} "
        f"({p['golden_cases_reviewed']}/{p['golden_cases_total']} cases reviewed)"
    )


def _main_agent(args: argparse.Namespace) -> None:
    import anthropic
    from dotenv import load_dotenv

    from librarian.agent import loop as agent

    load_dotenv(Path(__file__).parent.parent / ".env")
    entries = [e for e in load_golden_dataset(args.dataset) if e.split != "holdout"]
    if args.limit:
        entries = entries[: args.limit]

    client = anthropic.AsyncAnthropic()
    judge = LLMJudgeGrader(client, JUDGE_MODEL) if args.judge else None
    report = asyncio.run(run_agent_eval(entries, client=client, judge=judge))
    print(report)
    print(_golden_line(_resolve_dataset_path(args.dataset)))
    if args.verbose:
        _print_agent_failures(report)
    if args.save_baseline:
        path = _save_agent_baseline(
            report,
            Path(__file__).parent / "baselines",
            dataset_file=_resolve_dataset_path(args.dataset),
            model=agent.default_model(),
        )
        print(f"\nBaseline saved → {path}")


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run answer-quality graders over the golden dataset."
    )
    parser.add_argument("--dataset", default=None, help="Path to golden_dataset.json")
    parser.add_argument("--verbose", action="store_true", help="Print failures")
    parser.add_argument(
        "--save-baseline",
        action="store_true",
        help="Save scores to evals/baselines/",
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help="Retrieve via the live search core (report-only; floors do not gate)",
    )
    parser.add_argument(
        "--arm",
        choices=["lex", "sem", "graph", "nofts", "uniform", "course", "multihop"],
        default="sem",
        help="Live-mode ablation arm: lex (BM25 only), sem (current pipeline), "
        "graph (sem + one-hop typed expansion), nofts (fts forced off — the "
        "degraded substring-fallback path), uniform (sem on questions about uniformly "
        "sampled wiki pages), course (lesson search), multihop (graph expansion on the "
        "two-page questions)",
    )
    parser.add_argument(
        "--lost-ids",
        action="store_true",
        help="With --live, print gained and lost case ids against the newest saved baseline "
        "(report only, never fails)",
    )
    parser.add_argument(
        "--agent",
        action="store_true",
        help="BILLABLE: run each query through the chat agent and grade source-page "
        "recall + citation grounding (report-only)",
    )
    parser.add_argument(
        "--judge",
        action="store_true",
        help="BILLABLE: with --agent, also score answers with the LLM judge",
    )
    parser.add_argument(
        "--limit", type=int, default=0, help="With --agent, run only the first N entries"
    )
    args = parser.parse_args()

    if args.arm != "sem" and not args.live:
        parser.error("--arm applies to live mode only (add --live)")
    if (args.judge or args.limit) and not args.agent:
        parser.error("--judge and --limit apply to agent mode only (add --agent)")
    if args.agent:
        if args.live:
            parser.error("--agent and --live are separate modes")
        _main_agent(args)
        return

    report = run(dataset_path=args.dataset, verbose=args.verbose, live=args.live, arm=args.arm)
    print(report)
    print(_golden_line(_resolve_dataset_path(args.dataset, args.arm)))

    # Gate on floors. Oracle mode uses the global floors. Live mode gates only
    # the arms with a committed baseline (see LIVE_ARM_FLOORS) — `lex` and `graph` are
    # ablations with no regression contract, so they stay report-only.
    if args.live:
        floors = LIVE_ARM_FLOORS.get(args.arm)
        gating = floors is not None
    else:
        floors = {"hit_rate": HIT_RATE_FLOOR, "mrr": MRR_FLOOR}
        gating = True

    if args.save_baseline:
        baseline_dir = Path(__file__).parent / "baselines"
        dataset_file = _resolve_dataset_path(args.dataset, args.arm)
        if args.live:
            prefix = f"live-{args.arm}"
            if "multihop" in dataset_file.stem and args.arm != "multihop":
                prefix += "-multihop"
        else:
            prefix = "baseline"
        path = _save_baseline(
            report,
            baseline_dir,
            prefix=prefix,
            arm=args.arm,
            dataset_file=dataset_file,
            floors=floors,
        )
        print(f"\nBaseline saved → {path}")

    if args.lost_ids and args.live:
        _report_lost_cases(report, args.arm, _resolve_dataset_path(args.dataset, args.arm), floors)

    failures = []
    if floors is not None:
        if report.hit_rate < floors["hit_rate"]:
            failures.append(f"hit_rate {report.hit_rate:.3f} < floor {floors['hit_rate']}")
        if report.mean_reciprocal_rank < floors["mrr"]:
            failures.append(f"MRR {report.mean_reciprocal_rank:.3f} < floor {floors['mrr']}")

    if failures:
        print("\nFLOOR VIOLATIONS:")
        for f in failures:
            print(f"  {f}")
        if gating:
            sys.exit(1)
    elif floors is None:
        print(f"\n(arm '{args.arm}' has no regression floor — report-only)")
    else:
        print("\nAll floors passed.")


if __name__ == "__main__":
    main()
