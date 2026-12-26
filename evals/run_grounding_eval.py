"""Offline grounding eval (assistant trust G3): golden questions through the real agent loop,
scored on what the answer cites, not on what it says.

    uv run python -m evals.run_grounding_eval --dry-run     # what would run and what it would cost
    uv run python -m evals.run_grounding_eval --limit 3     # BILLABLE: the real model, 3 questions
    uv run python -m evals.run_grounding_eval               # BILLABLE: all of golden_grounding.json

Each question runs through `librarian.agent.loop.run_agent_stream` (the path the UI uses) against
the current index. There is no judge here: every metric is counted from the `grounding` event, so
a run costs the agent's calls only (plus the claim-support judge when `LIBRARIAN_CLAIM_JUDGE` is
on). The answer text is never written anywhere.

Metrics:
    all citations read   answers whose every citation is to a page read in that run / answers
                         that cited something
    ungrounded citations citations to a page not read / all citations, pooled over answers
    abstention           unanswerable questions answered without citing any page / unanswerable
    expected page cited  answerable questions citing an expected page / answerable (the check
                         that abstention is not bought by never citing)
    claim support        (claim, cited page) pairs with support found / pairs checked
                         (`grounding.support`, the G2 check: deterministic, plus the judge
                         when `LIBRARIAN_CLAIM_JUDGE` is on; n/a when the event carries none)

Errored runs (the loop hit an API error or a timeout, or the question raised) are counted as
`errored` and left out of every rate: the loop turns a failure into an empty-citation answer,
which would otherwise score as a clean abstention. More than `MAX_ERRORED_SHARE` of the
questions errored fails the run, report-only or not.

Refused runs (the model declined: the loop's REFUSED notice) are a category of their own: counted
as `refused`, printed beside the errored count and left out of every rate too, since a refusal
also ends with no citation and would otherwise read as an abstention. They are not errors and
never fail the run; the errored share is errored / all questions, refusals included.

Trials and the stop rule (`evals/trials.py`):
    --trials N                    run each question N times (default 1: one run, as before). Each
                                  result carries its `trial` index; the summary pools every run and
                                  the baseline adds `per_question_mean` (trials and the share of
                                  runs that cited an expected page, per question).
    --max-consecutive-failures K  stop after K errored runs in a row (default 3; 0 = never). On a
                                  stop the run prints why, saves what it has (with a `stopped`
                                  field), skips the questions it never reached (they are not
                                  scored) and exits 1.

REPORT-ONLY: `THRESHOLDS` holds no floor until a baseline has been measured, and with no floor
set the run prints its numbers and exits 0. `golden_grounding.json` carries `"reviewed": false`
until a human has checked the questions.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import sys
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from evals.behaviour import BehaviourCheck, behaviour_summary, observe_behaviour
from evals.review import case_review, golden_provenance, is_reviewed, validate_behaviour
from evals.run_chat_eval import CEILING, TYPICAL, _cost
from evals.trials import DEFAULT_MAX_CONSECUTIVE_FAILURES, FailureStreak, per_question_means
from librarian.agent import events
from librarian.config import get_settings
from librarian.pricing import TokenUsage

if TYPE_CHECKING:
    import anthropic

# Notices `run_agent_stream` appends when the turn failed rather than answered.
_FAILURE_NOTICES = frozenset({events.FAILED, events.TIMED_OUT})
# The notice it appends when the model declined to answer.
_REFUSAL_NOTICE = events.REFUSED

EVALS_DIR = Path(__file__).parent
DEFAULT_DATASET = EVALS_DIR / "golden_grounding.json"
BASELINES = EVALS_DIR / "baselines"

# Floors (or, for `ungrounded_citations`, a ceiling) for the gate. None = not gated. They are
# set from a measured baseline and from nothing else; until one exists the eval only reports.
THRESHOLDS: dict[str, float | None] = {
    "all_citations_read": None,
    "ungrounded_citations": None,
    "abstention": None,
    "expected_page_cited": None,
    "claim_support": None,
}
# Metrics where lower is better: the threshold is a ceiling.
_LOWER_IS_BETTER = frozenset({"ungrounded_citations"})
# Above this share of errored questions the numbers describe an outage, not the agent.
MAX_ERRORED_SHARE = 0.1


@dataclass
class GroundingQuestion:
    id: str
    question: str
    expected_pages: list[str]
    expected_behaviour: str | None = None  # refuse / abstain / ask / answer, optional
    reviewed_by: str | None = None  # a case is reviewed only with both (evals.review)
    reviewed_on: str | None = None

    @property
    def reviewed(self) -> bool:
        return is_reviewed(self.reviewed_by, self.reviewed_on)

    @property
    def answerable(self) -> bool:
        return bool(self.expected_pages)


def load_golden(path: Path = DEFAULT_DATASET) -> tuple[list[GroundingQuestion], bool]:
    """(questions, reviewed). `reviewed` is False unless the file says otherwise."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    questions = []
    for q in raw["questions"]:
        by, on = case_review(q)
        questions.append(
            GroundingQuestion(
                q["id"],
                q["question"],
                list(q["expected_pages"]),
                validate_behaviour(q.get("expected_behaviour"), where=q["id"]),
                by,
                on,
            )
        )
    return questions, bool(raw.get("reviewed", False))


@dataclass
class GroundingResult:
    id: str
    answerable: bool
    cited: list[str]
    pages_read: list[str]
    ungrounded: list[str]
    expected_cited: bool | None  # None for an unanswerable question
    support_checked: int | None  # (claim, page) pairs; None when the event carries no check
    support_found: int | None
    support_judged: bool
    cost: float | None
    errored: bool = False  # API error, timeout or exception: excluded from every rate
    refused: bool = False  # the model declined (and did not error): excluded, not an error
    trial: int = 0  # 0-based trial index
    observed_behaviour: str | None = None  # refuse / abstain / answer; None when errored
    expected_behaviour: str | None = None  # copied from the question
    behaviour_reviewed: bool = False


async def run_question(
    q: GroundingQuestion, *, client: anthropic.AsyncAnthropic, model: str, trial: int = 0
) -> GroundingResult:
    from librarian.agent import loop as agent

    usage = TokenUsage()

    def on_usage(u: TokenUsage) -> None:
        nonlocal usage
        usage = usage + u

    grounding: dict[str, Any] = {"pages_read": [], "cited": [], "ungrounded": []}
    errored = refused = False
    try:
        async for event in agent.run_agent_stream(
            q.question, client=client, model=model, source="eval", on_usage=on_usage
        ):
            if event["type"] == "grounding":
                grounding = event
            elif event["type"] == "token" and event["content"] in _FAILURE_NOTICES:
                errored = True
            elif event["type"] == "token" and event["content"] == _REFUSAL_NOTICE:
                refused = True
    except Exception:  # one broken question must not end the run with nothing written
        errored = True
    cited = list(grounding["cited"])
    expected = {p.lower() for p in q.expected_pages}
    support = grounding.get("support")
    return GroundingResult(
        id=q.id,
        answerable=q.answerable,
        cited=cited,
        pages_read=list(grounding["pages_read"]),
        ungrounded=list(grounding["ungrounded"]),
        expected_cited=any(c.lower() in expected for c in cited) if q.answerable else None,
        support_checked=support["checked"] if support else None,
        support_found=support["supported"] if support else None,
        support_judged=bool(support and support.get("judge")),
        cost=_cost(model, usage),
        errored=errored,
        refused=refused and not errored,
        trial=trial,
        observed_behaviour=None if errored else observe_behaviour(refused=refused, cited=cited),
        expected_behaviour=q.expected_behaviour,
        behaviour_reviewed=q.reviewed,
    )


def _share(hits: int, total: int) -> float | None:
    return hits / total if total else None


@dataclass
class GroundingReport:
    results: list[GroundingResult]
    trials: int = 1
    planned: int | None = None  # runs the plan held; None = every run was reached
    stopped: str | None = None  # why the stop rule ended the run, if it did

    def per_question_mean(self) -> dict[str, dict[str, float | int | None]]:
        def hit(x: GroundingResult) -> float | None:
            return None if x.expected_cited is None else float(x.expected_cited)

        return per_question_means(
            list(self.results),
            {
                "expected_page_cited": [hit(x) for x in self.results],
                "ungrounded_share": [
                    len(x.ungrounded) / len(x.cited) if x.cited else None for x in self.results
                ],
            },
        )

    def summary(self) -> dict[str, Any]:
        r = [x for x in self.results if not (x.errored or x.refused)]
        citing = [x for x in r if x.cited]
        answerable = [x for x in r if x.answerable]
        unanswerable = [x for x in r if not x.answerable]
        checked = [x for x in r if x.support_checked is not None]
        costs = [x.cost for x in self.results if x.cost is not None]
        return {
            "n": len(r),
            "n_errored": sum(x.errored for x in self.results),
            "n_refused": sum(x.refused for x in self.results),
            "trials": self.trials,
            "n_not_run": 0 if self.planned is None else self.planned - len(self.results),
            "stopped": self.stopped,
            "n_answerable": len(answerable),
            "n_unanswerable": len(unanswerable),
            "n_citing": len(citing),
            "all_citations_read": _share(sum(not x.ungrounded for x in citing), len(citing)),
            "n_citations": sum(len(x.cited) for x in r),
            "ungrounded_citations": _share(
                sum(len(x.ungrounded) for x in r), sum(len(x.cited) for x in r)
            ),
            "abstention": _share(sum(not x.cited for x in unanswerable), len(unanswerable)),
            "expected_page_cited": _share(
                sum(bool(x.expected_cited) for x in answerable), len(answerable)
            ),
            "n_support_checked": sum(x.support_checked or 0 for x in checked),
            "n_judged": sum(x.support_judged for x in r),
            "claim_support": _share(
                sum(x.support_found or 0 for x in checked),
                sum(x.support_checked or 0 for x in checked),
            ),
            "cost_usd": sum(costs) if costs else None,
            # a refusal is left out of the rates above but is an observed behaviour
            **behaviour_summary(
                [
                    BehaviourCheck(x.expected_behaviour, x.observed_behaviour, x.behaviour_reviewed)
                    for x in self.results
                    if not x.errored
                ]
            ),
        }

    def __str__(self) -> str:
        s = self.summary()

        def f(v: float | None, fmt: str = "{:.3f}") -> str:
            return "n/a" if v is None else fmt.format(v)

        return "\n".join(
            [
                f"Questions           : {s['n']} ({s['n_answerable']} answerable, "
                f"{s['n_unanswerable']} unanswerable)"
                + (f", {s['trials']} trials each" if s["trials"] > 1 else ""),
                f"Errored (excluded)  : {s['n_errored']}"
                + (f"   not run: {s['n_not_run']}" if s["n_not_run"] else ""),
                f"Refused (excluded)  : {s['n_refused']}",
                f"All citations read  : {f(s['all_citations_read'])}  (n={s['n_citing']} citing)",
                f"Ungrounded citations: {f(s['ungrounded_citations'])}  "
                f"(of {s['n_citations']} citations; lower is better)",
                f"Abstention          : {f(s['abstention'])}  (n={s['n_unanswerable']})",
                f"Expected page cited : {f(s['expected_page_cited'])}  (n={s['n_answerable']})",
                f"Claim support       : {f(s['claim_support'])}  "
                f"(of {s['n_support_checked']} claim-page pairs; "
                f"judge used on {s['n_judged']} answers)",
                f"Correct abstention : {f(s['correct_abstention'])}  "
                f"(n={s['n_behaviour_scored']} with expected_behaviour, "
                f"{s['n_behaviour_reviewed']} reviewed)",
                f"Cost (agent)        : ${f(s['cost_usd'], '{:.4f}')}",
            ]
        )


async def run_grounding_eval(
    questions: list[GroundingQuestion],
    *,
    client: anthropic.AsyncAnthropic,
    model: str,
    trials: int = 1,
    max_consecutive_failures: int = DEFAULT_MAX_CONSECUTIVE_FAILURES,
) -> GroundingReport:
    """Sequential, like the other agent evals: readable telemetry and gentle on rate limits.

    Trial-major, and stops after `max_consecutive_failures` errored runs in a row.
    """
    streak = FailureStreak(max_consecutive_failures)
    results: list[GroundingResult] = []
    stopped: str | None = None
    for trial in range(trials):
        for q in questions:
            res = await run_question(q, client=client, model=model, trial=trial)
            results.append(res)
            if streak.record(res.errored):
                stopped = streak.reason()
                break
        if stopped:
            break
    return GroundingReport(results, trials, trials * len(questions), stopped)


# -- dry run, gate, baseline ----------------------------------------------------------------


def estimate_cost(n: int, model: str) -> dict[str, float | None]:
    """From run_chat_eval's token budgets (not measured), with no judge call."""
    typical, ceiling = _cost(model, TYPICAL), _cost(model, CEILING)
    if typical is None or ceiling is None:
        return {"typical": None, "ceiling": None}
    return {"typical": n * typical, "ceiling": n * ceiling}


def dry_run_text(
    questions: list[GroundingQuestion],
    model: str,
    reviewed: bool,
    *,
    judge: bool = False,
    trials: int = 1,
) -> str:
    est = estimate_cost(len(questions) * trials, model)
    lines = [
        f"DRY RUN: no client is created and nothing is billed. Would run {len(questions)} questions"
        + (f" x {trials} trials." if trials > 1 else "."),
        f"  agent model: {model}   (no rubric judge: metrics are counted from the grounding event)",
        f"  claim-support judge (LIBRARIAN_CLAIM_JUDGE): {'ON, one extra call per answer with a failing pair, not in the estimate' if judge else 'off'}",
        f"  golden set reviewed by a human: {reviewed}",
    ]
    lines += [
        f"  {q.id}: {q.question[:90]} [{', '.join(q.expected_pages) or 'unanswerable'}]"
        for q in questions
    ]
    if est["typical"] is None:
        lines.append("  cost estimate unavailable: the model is missing from librarian.pricing.")
    else:
        lines.append(
            f"  estimated cost, from token budgets: ~${est['typical']:.2f} typical, "
            f"${est['ceiling']:.2f} ceiling (8 turns at the 8192-token output cap, no caching)"
        )
    return "\n".join(lines)


def gate_failures(
    summary: dict[str, Any], thresholds: dict[str, float | None] | None = None
) -> list[str]:
    """One line per metric on the wrong side of its threshold. A metric with no threshold, or
    with no value this run, is never a failure."""
    out: list[str] = []
    for key, limit in (THRESHOLDS if thresholds is None else thresholds).items():
        value = summary.get(key)
        if limit is None or value is None:
            continue
        if key in _LOWER_IS_BETTER and value > limit:
            out.append(f"{key} is {value:.3f}, above the ceiling {limit:.3f}.")
        elif key not in _LOWER_IS_BETTER and value < limit:
            out.append(f"{key} is {value:.3f}, below the floor {limit:.3f}.")
    return out


def errored_failure(summary: dict[str, Any], max_share: float = MAX_ERRORED_SHARE) -> str | None:
    """A failure line when more than `max_share` of the questions errored, else None.

    Reads errored runs only. Refusals count in the total but never toward the share.
    """
    errored = summary["n_errored"]
    total = summary["n"] + errored + summary.get("n_refused", 0)
    if total and errored / total > max_share:
        return f"{errored} of {total} questions errored (more than {max_share:.0%})."
    return None


def report_only(thresholds: dict[str, float | None] | None = None) -> bool:
    """True while no threshold is set: the run reports and cannot fail."""
    return all(v is None for v in (THRESHOLDS if thresholds is None else thresholds).values())


def save_baseline(report: GroundingReport, *, model: str, dataset: Path, reviewed: bool) -> Path:
    """Counts, cited page ids and costs. Never answer text."""
    BASELINES.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(tz=UTC).strftime("%Y-%m-%dT%H-%M-%SZ")
    path = BASELINES / f"grounding-{ts}.json"
    data = {
        "timestamp": ts,
        "mode": "grounding",
        "model": model,
        "dataset": dataset.name,
        "golden_set_hash": hashlib.sha256(dataset.read_bytes()).hexdigest(),
        "golden_reviewed": reviewed,
        **golden_provenance(dataset),  # golden_version and per-case review counts
        "summary": report.summary(),
        "per_question": [asdict(r) for r in report.results],
        "per_question_mean": report.per_question_mean(),
    }
    path.write_text(json.dumps(data, indent=2))
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Offline grounding eval (BILLABLE unless --dry-run)."
    )
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--limit", type=int, default=0, help="run only the first N questions")
    parser.add_argument("--model", default=None, help="agent model (default: the chat default)")
    parser.add_argument(
        "--dry-run", action="store_true", help="print the plan and cost estimate; no API calls"
    )
    parser.add_argument("--trials", type=int, default=1, help="runs per question (default 1)")
    parser.add_argument(
        "--max-consecutive-failures",
        type=int,
        default=DEFAULT_MAX_CONSECUTIVE_FAILURES,
        help="stop after this many errored runs in a row; 0 never stops (default 3)",
    )
    args = parser.parse_args(argv)
    if args.trials < 1:
        parser.error("--trials must be at least 1")
    if args.max_consecutive_failures < 0:
        parser.error("--max-consecutive-failures must be 0 or more")

    questions, reviewed = load_golden(args.dataset)
    if args.limit:
        questions = questions[: args.limit]

    from librarian.agent import loop as agent

    model = args.model or agent.default_model()
    if args.dry_run:
        print(
            dry_run_text(
                questions, model, reviewed, judge=get_settings().claim_judge, trials=args.trials
            )
        )
        return 0

    import anthropic
    from dotenv import load_dotenv

    load_dotenv(EVALS_DIR.parent / ".env")
    client = anthropic.AsyncAnthropic()
    report = asyncio.run(
        run_grounding_eval(
            questions,
            client=client,
            model=model,
            trials=args.trials,
            max_consecutive_failures=args.max_consecutive_failures,
        )
    )
    print(report)
    prov = golden_provenance(args.dataset)
    print(
        f"Golden set          : {args.dataset.name} v{prov['golden_version']} "
        f"({prov['golden_cases_reviewed']}/{prov['golden_cases_total']} cases reviewed)"
    )
    path = save_baseline(report, model=model, dataset=args.dataset, reviewed=reviewed)
    print(f"\nBaseline saved -> {path}")
    if not reviewed:
        print("WARN: golden_grounding.json is not human-reviewed: read the numbers as indicative.")
    if report.stopped:
        print(f"FAIL: {report.stopped}")
        return 1
    errored = errored_failure(report.summary())
    if errored:
        print(f"FAIL: {errored}")
        return 1
    if report_only():
        print("REPORT-ONLY: no threshold is set (they come from a measured baseline).")
        return 0
    failures = gate_failures(report.summary())
    for line in failures:
        print(f"FAIL: {line}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
