"""Offline chat-answer eval (phase 4b item 5): golden questions through the real agent loop.

    uv run python -m evals.run_chat_eval --dry-run          # what would run and what it would cost
    uv run python -m evals.run_chat_eval --limit 5          # BILLABLE: the real model, 5 questions
    uv run python -m evals.run_chat_eval                    # BILLABLE: all of evals/golden_chat.json

Each question runs through `librarian.agent.loop.run_agent_stream` (the path the UI uses) against
the current index. The answer text is held in memory for the judge and never written anywhere: the
baseline keeps scores, cited page ids and costs only. An LLM judge scores each rubric line 0 to 1.
The judge is the oracle, so its scores are WARN-only: they print warning lines and never fail
the run. Questions that error (API error, timeout, exception) are left out of every score. When
more than 10% of them error (`MAX_ERRORED_SHARE`, shared with the grounding eval), the numbers
describe an outage rather than the agent, so the run exits 1.

Metrics:
    grounding           share of answers with no citation to a page the run did not read
    citation precision  cited pages that are expected / pages cited, over answerable questions that
                        cited something
    cited recall        expected pages cited / expected, over answerable questions
    rubric score        mean of the judge's per-line scores, 0 to 1
    tutor rubric        the rubric score over study questions only
    no-answer clean     share of no-answer questions where the answer cites no page

A question with a `study` object (deck/card, quiz/question or lesson ids, as the chat request's
`study` field) runs in tutor mode: its brief is built by `courses.study_brief`, as the server does.
A study question with no expected pages is graded on its rubric, not counted as a no-answer one.

`golden_chat.json` carries `"reviewed": false` until a human has checked the questions.

Trials and the stop rule (`evals/trials.py`):
    --trials N                    run each question N times (default 1: one run, as before). Each
                                  result carries its `trial` index; the summary pools every run and
                                  the baseline adds `per_question_mean` (trials and mean rubric
                                  score per question).
    --max-consecutive-failures K  stop after K provider failures in a row (default 3; 0 = never).
                                  A run is a provider failure when it is `errored`: the loop ended
                                  in its failure or timeout notice, or the agent or judge call
                                  raised. Errored runs are counted apart and left out of every
                                  rate. On a stop the run prints why, saves what it has (with a
                                  `stopped` field), skips the questions it never reached (they are
                                  not scored) and exits 1.

`judge_agreement` compares the judge with human rubric scores (`human_scores` on a golden entry).
No entry has them yet: that waits on the human review, issue #215. `judge_agreement_stats` adds
within-one-point agreement and Spearman rank correlation (`evals/agreement.py`); the baseline
records them under `judge_agreement`.

Three scores are kept apart in the summary: correctness (`rubric_score`, `cited_recall`),
grounding (`grounding`, `citation_precision`) and correct abstention (`correct_abstention`: the
observed behaviour matches a case's `expected_behaviour`; `evals/behaviour.py`). Every baseline
names the golden set's `golden_version` (`evals/golden_versions.json`) and how many cases carry
`reviewed_by` and `reviewed_on` (`evals/review.py`).
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import re
import sys
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from evals.agreement import agreement_stats
from evals.behaviour import BehaviourCheck, behaviour_summary, observe_behaviour
from evals.graders import AgentGrader, AgentRun, GoldenEntry
from evals.review import case_review, golden_provenance, is_reviewed, validate_behaviour
from evals.trials import DEFAULT_MAX_CONSECUTIVE_FAILURES, FailureStreak, per_question_means
from librarian.agent import events
from librarian.pricing import TokenUsage, cost_usd

if TYPE_CHECKING:
    import anthropic

EVALS_DIR = Path(__file__).parent
DEFAULT_DATASET = EVALS_DIR / "golden_chat.json"
BASELINES = EVALS_DIR / "baselines"
JUDGE_MODEL = os.getenv("EVAL_CHAT_JUDGE_MODEL", "claude-sonnet-5-5")

# Dry-run estimate, from token budgets (not measured). Typical: 5 model turns of ~9k uncached input
# (system, tool specs, growing tool results) and ~400 output. Ceiling: librarian.agent.loop's 8
# turns of ~25k input and its 8192 max_tokens. Judge: ~1.5k in, ~400 out. No cache discount.
TYPICAL = TokenUsage(input=5 * 9_000, output=5 * 400)
CEILING = TokenUsage(input=8 * 25_000, output=8 * 8_192)
JUDGE_USAGE = TokenUsage(input=1_500, output=400)

# A fall of more than this against the latest saved baseline is a warning.
WARN_DROP = 0.10
# Notices `run_agent_stream` appends when the turn failed rather than answered.
_FAILURE_NOTICES = frozenset({events.FAILED, events.TIMED_OUT})

# Notices `run_agent_stream` appends when the turn failed rather than answered.
_FAILURE_NOTICES = frozenset({events.FAILED, events.TIMED_OUT})


@dataclass
class ChatQuestion:
    id: str
    question: str
    expected_pages: list[str]
    rubric: list[str]
    study: dict[str, Any] | None = None
    human_scores: list[float] | None = None  # a human's score per rubric line (issue #215)
    expected_behaviour: str | None = None  # refuse / abstain / ask / answer, optional
    reviewed_by: str | None = None  # a case is reviewed only with both (evals.review)
    reviewed_on: str | None = None

    @property
    def reviewed(self) -> bool:
        return is_reviewed(self.reviewed_by, self.reviewed_on)

    @property
    def answerable(self) -> bool:
        return bool(self.expected_pages)


def load_chat_golden(path: Path = DEFAULT_DATASET) -> tuple[list[ChatQuestion], bool]:
    """(questions, reviewed). `reviewed` is False unless the file says otherwise."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    questions = []
    for q in raw["questions"]:
        by, on = case_review(q)
        questions.append(
            ChatQuestion(
                q["id"],
                q["question"],
                list(q["expected_pages"]),
                list(q["rubric"]),
                q.get("study"),
                q.get("human_scores"),
                validate_behaviour(q.get("expected_behaviour"), where=q["id"]),
                by,
                on,
            )
        )
    return questions, bool(raw.get("reviewed", False))


# -- judge --------------------------------------------------------------------------------

_JUDGE_SYSTEM = """You grade an answer from a knowledge-base assistant against rubric lines.

For each numbered rubric line give a score from 0 to 1: 1 when the answer satisfies the line,
0.5 when it does so in part, 0 when it does not or contradicts it. Judge the content only; ignore
inline citation markers like [page:some-id] and formatting.

Reply with only a JSON object: {"scores": [<one number per line, in order>], "rationale": "<one sentence>"}"""

_JSON_OBJ_RE = re.compile(r"\{.*\}", re.DOTALL)


def parse_rubric_reply(text: str, n_lines: int) -> tuple[list[float] | None, str]:
    """(scores, rationale); (None, raw) when the reply is not a verdict for exactly `n_lines` lines.

    An unparseable reply is left out of the mean rather than scored 0: it is a judge problem.
    """
    m = _JSON_OBJ_RE.search(text)
    if not m:
        return None, text.strip()
    try:
        obj = json.loads(m.group(0))
    except json.JSONDecodeError:
        return None, text.strip()
    scores = obj.get("scores")
    ok = (
        isinstance(scores, list)
        and len(scores) == n_lines
        and all(
            isinstance(s, int | float) and not isinstance(s, bool) and 0 <= s <= 1 for s in scores
        )
    )
    if not ok:
        return None, text.strip()
    return [float(s) for s in scores], str(obj.get("rationale", ""))


@dataclass
class RubricJudgment:
    scores: list[float] | None
    rationale: str
    usage: TokenUsage = field(default_factory=TokenUsage)

    @property
    def score(self) -> float | None:
        return sum(self.scores) / len(self.scores) if self.scores else None


def _usage_of(resp: object) -> TokenUsage:
    u = getattr(resp, "usage", None)

    def n(name: str) -> int:
        v = getattr(u, name, 0)
        return v if isinstance(v, int) and not isinstance(v, bool) else 0

    return TokenUsage(input=n("input_tokens"), output=n("output_tokens"))


async def judge_answer(
    client: anthropic.AsyncAnthropic, model: str, q: ChatQuestion, answer: str
) -> RubricJudgment:
    """One judge call per question (BILLABLE with a real client)."""
    lines = "\n".join(f"{i}. {line}" for i, line in enumerate(q.rubric, 1))
    prompt = f"Question:\n{q.question}\n\nRubric lines:\n{lines}\n\nAnswer:\n{answer}"
    resp = await client.messages.create(
        model=model,
        max_tokens=1024,
        system=_JUDGE_SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )
    text = "".join(b.text for b in resp.content if b.type == "text")
    scores, rationale = parse_rubric_reply(text, len(q.rubric))
    return RubricJudgment(scores, rationale, _usage_of(resp))


# -- run and grade ------------------------------------------------------------------------


@dataclass
class ChatResult:
    id: str
    answerable: bool
    tutor: bool
    cited: list[str]
    pages_read: list[str]
    ungrounded: list[str]
    grounded: bool
    citation_precision: float | None  # None when nothing was cited or no page is expected
    cited_recall: float | None  # None for no-answer questions
    rubric_score: float | None
    judge_rationale: str
    agent_cost: float | None
    judge_cost: float | None
    errored: bool = False  # provider failure (loop notice or exception): excluded from every rate
    trial: int = 0  # 0-based trial index
    rubric_scores: list[float] | None = None  # the judge's score per rubric line
    # Why the question never reached the agent (a bad golden entry); "" otherwise. Such a result is
    # also `errored`, but it is not a provider failure, so it does not feed the stop rule.
    entry_error: str = ""
    # refuse / abstain / answer, read from the run (evals.behaviour); None when errored.
    observed_behaviour: str | None = None
    expected_behaviour: str | None = None  # copied from the question
    behaviour_reviewed: bool = False


def _errored_result(
    q: ChatQuestion, *, trial: int, agent_cost: float | None, entry_error: str = ""
) -> ChatResult:
    """A result left out of every rate: nothing to ground, cite or judge."""
    return ChatResult(
        id=q.id,
        answerable=q.answerable,
        tutor=q.study is not None,
        cited=[],
        pages_read=[],
        ungrounded=[],
        grounded=False,
        citation_precision=None,
        cited_recall=None,
        rubric_score=None,
        judge_rationale="",
        agent_cost=agent_cost,
        judge_cost=None,
        errored=True,
        trial=trial,
        entry_error=entry_error,
    )


async def run_question(
    q: ChatQuestion,
    *,
    client: anthropic.AsyncAnthropic,
    model: str,
    judge_model: str,
    trial: int = 0,
) -> ChatResult:
    from librarian.agent import loop as agent

    usage = TokenUsage()

    def on_usage(u: TokenUsage) -> None:
        nonlocal usage
        usage = usage + u

    tokens: list[str] = []
    grounding: dict[str, Any] = {"pages_read": [], "cited": [], "ungrounded": []}
    study = None
    if q.study is not None:
        from librarian.courses import catalog as courses

        # A bad golden entry is recorded and skipped: raising here would end a paid run and
        # discard the results already bought (#264).
        try:
            study = courses.study_brief(**_study_kwargs(q.study))
            problem = None if study is not None else f"no public study item for {q.study}"
        except Exception as exc:
            problem = f"study lookup failed for {q.study}: {type(exc).__name__}: {exc}"
        if problem:
            return _errored_result(q, trial=trial, agent_cost=None, entry_error=problem)
    errored = False
    try:
        async for event in agent.run_agent_stream(
            q.question, client=client, model=model, source="eval", on_usage=on_usage, study=study
        ):
            if event["type"] == "token":
                tokens.append(event["content"])
                errored = errored or event["content"] in _FAILURE_NOTICES
            elif event["type"] == "grounding":
                grounding = event
    except Exception:  # one broken question must not end the run with nothing written
        errored = True
    if errored:
        # The loop turns a failure into an empty answer; scoring it would read as a clean
        # abstention. Skip the judge (billable) and count it apart.
        return _errored_result(q, trial=trial, agent_cost=_cost(model, usage))
    answer = "".join(tokens)  # in memory only: judged below, never stored

    run = AgentRun(
        answer=answer,
        pages_read=list(grounding["pages_read"]),
        cited=list(grounding["cited"]),
        ungrounded=list(grounding["ungrounded"]),
    )
    # AgentGrader supplies grounding and recall; it speaks GoldenEntry, so adapt the question.
    entry = GoldenEntry(
        id=q.id,
        category="chat",
        query=q.question,
        expected_answer="",
        source_pages=q.expected_pages,
        difficulty="",
    )
    graded = AgentGrader().grade_entry(entry, run)
    expected = {p.lower() for p in q.expected_pages}
    cited = [c.lower() for c in run.cited]
    precision = sum(c in expected for c in cited) / len(cited) if cited and q.answerable else None
    judgment = RubricJudgment(None, "")
    if not errored:  # an errored run has no answer to judge
        try:
            judgment = await judge_answer(client, judge_model, q, answer)
        except Exception:
            errored = True
    return ChatResult(
        id=q.id,
        answerable=q.answerable,
        tutor=q.study is not None,
        cited=run.cited,
        pages_read=run.pages_read,
        ungrounded=run.ungrounded,
        grounded=graded.grounded,
        citation_precision=precision,
        cited_recall=graded.cited_recall if q.answerable else None,
        rubric_score=judgment.score,
        judge_rationale=judgment.rationale,
        agent_cost=_cost(model, usage),
        judge_cost=_cost(judge_model, judgment.usage),
        errored=errored,
        trial=trial,
        rubric_scores=judgment.scores,
        observed_behaviour=observe_behaviour(refused=events.REFUSED in tokens, cited=run.cited),
        expected_behaviour=q.expected_behaviour,
        behaviour_reviewed=q.reviewed,
    )


def _study_kwargs(study: dict[str, Any]) -> dict[str, Any]:
    """A question's `study` object (the chat request's field names) as `study_brief` arguments."""
    return {("quiz_id" if k == "quiz" else k): v for k, v in study.items()}


def _cost(model: str, usage: TokenUsage) -> float | None:
    try:
        return cost_usd(model, usage)
    except KeyError:
        return None


def _mean(xs: list[float]) -> float | None:
    return sum(xs) / len(xs) if xs else None


@dataclass
class ChatReport:
    results: list[ChatResult]
    trials: int = 1
    planned: int | None = None  # runs the plan held; None = every run was reached
    stopped: str | None = None  # why the stop rule ended the run, if it did

    def per_question_mean(self) -> dict[str, dict[str, float | int | None]]:
        return per_question_means(
            list(self.results), {"rubric_score": [x.rubric_score for x in self.results]}
        )

    def summary(self) -> dict[str, Any]:
        r = [x for x in self.results if not x.errored]
        answerable = [x for x in r if x.answerable]
        no_answer = [x for x in r if not x.answerable and not x.tutor]
        tutor = [x.rubric_score for x in r if x.tutor and x.rubric_score is not None]
        precision = [x.citation_precision for x in r if x.citation_precision is not None]
        costs = [c for x in self.results for c in (x.agent_cost, x.judge_cost) if c is not None]
        return {
            "n": len(r),
            "n_errored": sum(x.errored for x in self.results),
            "trials": self.trials,
            "n_not_run": 0 if self.planned is None else self.planned - len(self.results),
            "stopped": self.stopped,
            "n_answerable": len(answerable),
            "n_no_answer": len(no_answer),
            "grounding": _mean([float(x.grounded) for x in r]),
            "citation_precision": _mean(precision),
            "n_precision": len(precision),
            "cited_recall": _mean(
                [x.cited_recall for x in answerable if x.cited_recall is not None]
            ),
            "rubric_score": _mean([x.rubric_score for x in r if x.rubric_score is not None]),
            "n_judged": sum(x.rubric_score is not None for x in r),
            "tutor_rubric": _mean(tutor),
            "n_tutor": sum(x.tutor for x in r),
            "no_answer_clean": _mean([float(not x.cited) for x in no_answer]),
            **behaviour_summary(
                [
                    BehaviourCheck(x.expected_behaviour, x.observed_behaviour, x.behaviour_reviewed)
                    for x in r
                ]
            ),
            "cost_usd": sum(costs) if costs else None,
            "bad_entries": sorted({x.id for x in self.results if x.entry_error}),
        }

    def __str__(self) -> str:
        s = self.summary()

        def f(v: float | None, fmt: str = "{:.3f}") -> str:
            return "n/a" if v is None else fmt.format(v)

        return "\n".join(
            [
                f"Questions         : {s['n']} ({s['n_answerable']} answerable, {s['n_no_answer']} no-answer)"
                + (f", {s['trials']} trials each" if s["trials"] > 1 else ""),
                f"Errored (excluded): {s['n_errored']}"
                + (f"   not run: {s['n_not_run']}" if s["n_not_run"] else ""),
                f"Grounding         : {f(s['grounding'])}",
                f"Citation precision: {f(s['citation_precision'])}  (n={s['n_precision']})",
                f"Cited recall      : {f(s['cited_recall'])}",
                f"Rubric score      : {f(s['rubric_score'])}  ({s['n_judged']}/{s['n']} judged)",
                f"Tutor rubric      : {f(s['tutor_rubric'])}  (n={s['n_tutor']})",
                f"No-answer clean   : {f(s['no_answer_clean'])}",
                f"Correct abstention: {f(s['correct_abstention'])}  "
                f"(n={s['n_behaviour_scored']} with expected_behaviour, "
                f"{s['n_behaviour_reviewed']} reviewed)",
                f"Cost (agent+judge): ${f(s['cost_usd'], '{:.4f}')}",
            ]
        )


async def run_chat_eval(
    questions: list[ChatQuestion],
    *,
    client: anthropic.AsyncAnthropic,
    model: str,
    judge_model: str,
    trials: int = 1,
    max_consecutive_failures: int = DEFAULT_MAX_CONSECUTIVE_FAILURES,
) -> ChatReport:
    """Sequential, like the other agent evals: readable telemetry and gentle on rate limits.

    Trial-major: every question once, then every question again, so a stopped run still holds
    whole passes. Stops after `max_consecutive_failures` errored runs in a row.
    """
    streak = FailureStreak(max_consecutive_failures)
    results: list[ChatResult] = []
    stopped: str | None = None
    for trial in range(trials):
        for q in questions:
            res = await run_question(
                q, client=client, model=model, judge_model=judge_model, trial=trial
            )
            results.append(res)
            if res.entry_error:  # a bad golden entry, not a provider failure
                continue
            if streak.record(res.errored):
                stopped = streak.reason()
                break
        if stopped:
            break
    return ChatReport(results, trials, trials * len(questions), stopped)


def judge_agreement_stats(
    questions: list[ChatQuestion], results: list[ChatResult]
) -> dict[str, Any]:
    """Exact, within-one-point and Spearman agreement over every human-labelled rubric line.

    Same inclusion rule as `judge_agreement`: entries with `human_scores` and a judged,
    non-errored result of the same length. With no human labels `n` is 0 and every stat is None.
    """
    labels = {q.id: q.human_scores for q in questions if q.human_scores}
    judge: list[float] = []
    human: list[float] = []
    for r in results:
        h = labels.get(r.id)
        if h is None or r.errored or r.rubric_scores is None or len(h) != len(r.rubric_scores):
            continue
        judge += r.rubric_scores
        human += h
    return agreement_stats(judge, human)


def judge_agreement(questions: list[ChatQuestion], results: list[ChatResult]) -> float | None:
    """Share of rubric lines where the judge's score equals the human's, or None.

    Only entries with `human_scores` and a judged, non-errored result count. No golden entry
    carries a human label yet (`"reviewed": false`; the review is issue #215), so this returns
    None today: it waits on #215. It reports agreement only and gates nothing.
    """
    labels = {q.id: q.human_scores for q in questions if q.human_scores}
    same = total = 0
    for r in results:
        human = labels.get(r.id)
        if human is None or r.errored or r.rubric_scores is None:
            continue
        if len(human) != len(r.rubric_scores):
            continue
        total += len(human)
        same += sum(abs(h - j) < 1e-9 for h, j in zip(human, r.rubric_scores, strict=True))
    return same / total if total else None


# -- dry run, warnings, baseline ------------------------------------------------------------


def estimate_cost(n: int, model: str, judge_model: str) -> dict[str, float | None]:
    """`n` is the number of runs (questions x trials)."""
    typical = _cost(model, TYPICAL)
    ceiling = _cost(model, CEILING)
    judge = _cost(judge_model, JUDGE_USAGE)
    if typical is None or ceiling is None or judge is None:
        return {"typical": None, "ceiling": None}
    return {"typical": n * (typical + judge), "ceiling": n * (ceiling + judge)}


def dry_run_text(
    questions: list[ChatQuestion], model: str, judge_model: str, reviewed: bool, trials: int = 1
) -> str:
    est = estimate_cost(len(questions) * trials, model, judge_model)
    lines = [
        f"DRY RUN: no client is created and nothing is billed. Would run {len(questions)} questions"
        + (f" x {trials} trials." if trials > 1 else "."),
        f"  agent model: {model}   judge model: {judge_model}",
        f"  golden set reviewed by a human: {reviewed}",
    ]
    lines += [
        f"  {q.id}: {q.question[:90]} [{', '.join(q.expected_pages) or ('tutor' if q.study else 'no answer')}]"
        for q in questions
    ]
    if est["typical"] is None:
        lines.append("  cost estimate unavailable: a model is missing from librarian.pricing.")
    else:
        lines.append(
            f"  estimated cost, from token budgets: ~${est['typical']:.2f} typical, "
            f"${est['ceiling']:.2f} ceiling (8 turns at the 8192-token output cap, no caching)"
        )
    return "\n".join(lines)


def latest_baseline(directory: Path = BASELINES) -> dict[str, Any] | None:
    files = sorted(directory.glob("chat-*.json"))
    return json.loads(files[-1].read_text()) if files else None


def warnings(summary: dict[str, Any], baseline: dict[str, Any] | None, reviewed: bool) -> list[str]:
    out: list[str] = []
    if not reviewed:
        out.append("golden_chat.json is not human-reviewed: read the scores as indicative.")
    if summary.get("n_errored"):
        out.append(
            f"{summary['n_errored']} question(s) could not run and are left out of every score."
        )
    if summary.get("bad_entries"):
        out.append(
            "golden entries with no usable study item (fix the golden file): "
            + ", ".join(summary["bad_entries"])
        )
    if baseline is None:
        out.append("no earlier chat baseline to compare with.")
        return out
    prev = baseline["summary"]
    for key in ("grounding", "citation_precision", "cited_recall", "rubric_score"):
        now, was = summary.get(key), prev.get(key)
        if now is not None and was is not None and was - now > WARN_DROP:
            out.append(f"{key} fell from {was:.3f} to {now:.3f} (more than {WARN_DROP:.2f}).")
    return out


def save_baseline(
    report: ChatReport,
    *,
    model: str,
    judge_model: str,
    dataset: Path,
    reviewed: bool,
    agreement: dict[str, Any] | None = None,
) -> Path:
    """Scores, cited page ids and costs. Never answer text."""
    BASELINES.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(tz=UTC).strftime("%Y-%m-%dT%H-%M-%SZ")
    path = BASELINES / f"chat-{ts}.json"
    data = {
        "timestamp": ts,
        "mode": "chat",
        "model": model,
        "judge_model": judge_model,
        "dataset": dataset.name,
        "golden_set_hash": hashlib.sha256(dataset.read_bytes()).hexdigest(),
        "golden_reviewed": reviewed,
        **golden_provenance(dataset),  # golden_version and per-case review counts
        "judge_agreement": agreement,  # judge vs human_scores; n = 0 until #215's hand-scoring
        "summary": report.summary(),
        "per_question": [asdict(r) for r in report.results],
        "per_question_mean": report.per_question_mean(),
    }
    path.write_text(json.dumps(data, indent=2))
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Offline chat-answer eval (BILLABLE unless --dry-run)."
    )
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--limit", type=int, default=0, help="run only the first N questions")
    parser.add_argument("--model", default=None, help="agent model (default: the chat default)")
    parser.add_argument("--judge-model", default=JUDGE_MODEL)
    parser.add_argument("--trials", type=int, default=1, help="runs per question (default 1)")
    parser.add_argument(
        "--max-consecutive-failures",
        type=int,
        default=DEFAULT_MAX_CONSECUTIVE_FAILURES,
        help="stop after this many provider failures in a row; 0 never stops (default 3)",
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="print the plan and cost estimate; no API calls"
    )
    args = parser.parse_args(argv)
    if args.trials < 1:
        parser.error("--trials must be at least 1")
    if args.max_consecutive_failures < 0:
        parser.error("--max-consecutive-failures must be 0 or more")

    questions, reviewed = load_chat_golden(args.dataset)
    if args.limit:
        questions = questions[: args.limit]

    from librarian.agent import loop as agent

    model = args.model or agent.default_model()
    if args.dry_run:
        print(dry_run_text(questions, model, args.judge_model, reviewed, args.trials))
        return 0

    import anthropic
    from dotenv import load_dotenv

    load_dotenv(EVALS_DIR.parent / ".env")
    client = anthropic.AsyncAnthropic()
    report = asyncio.run(
        run_chat_eval(
            questions,
            client=client,
            model=model,
            judge_model=args.judge_model,
            trials=args.trials,
            max_consecutive_failures=args.max_consecutive_failures,
        )
    )
    print(report)
    previous = latest_baseline()
    agreement = judge_agreement_stats(questions, report.results)
    path = save_baseline(
        report,
        model=model,
        judge_model=args.judge_model,
        dataset=args.dataset,
        reviewed=reviewed,
        agreement=agreement,
    )
    prov = golden_provenance(args.dataset)
    print(
        f"Golden set        : {args.dataset.name} v{prov['golden_version']} "
        f"({prov['golden_cases_reviewed']}/{prov['golden_cases_total']} cases reviewed)"
    )
    if agreement["n"]:
        print(
            f"Judge vs human    : exact {agreement['exact']:.3f}, within one "
            f"{agreement['within_one']:.3f}, Spearman {agreement['spearman']}  (n={agreement['n']})"
        )
    for w in warnings(report.summary(), previous, reviewed):
        print(f"WARN: {w}")
    print(f"\nBaseline saved -> {path}")
    if report.stopped:
        print(f"FAIL: {report.stopped}")
        return 1
    from evals.run_grounding_eval import errored_failure  # it imports this module

    errored = errored_failure(report.summary())
    if errored:
        print(f"FAIL: {errored}")
        return 1
    return 0  # the judge's scores are WARN-only: the judge is the oracle


if __name__ == "__main__":
    sys.exit(main())
