---
imported_hash: ddc027ddce4c561d
title: 5 — Long-Running Loops
summary: A loop that runs for hours outlives the conversation that started it.
order: 6
kind: reading
section: Notes
tier: practitioner
origin: web-authored
sources:
- https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- https://notes.kodekloud.com/docs/Loop-Engineering/Components/Memory/page.md
- https://medium.com/@adnanmasood/loop-engineering-a-guide-for-engineers-and-practitioners-893bb65ea943
- https://ghuntley.com/ralph/
- https://www.aibuilderclub.com/blog/loop-engineering-anthropic-playbook
- https://arxiv.org/abs/2608.27454
- https://arxiv.org/abs/2610.20563
- https://arxiv.org/abs/2611.31027
confidence: high
cleaned: 2026-11-01
source: learn-ai-engineering/ai-engineering/04-loop-engineering/notes/05-long-running-loops.md
---

# 5 — Long-Running Loops

> Context is a budget, not a bucket. A loop that runs for hours must forget on purpose and remember on disk.

A loop that runs for hours outlives the conversation that started it. Each pass adds tool output and errors to the transcript until the agent loses the thread, wraps up early near the limit, or stops at session end and restarts blank. Without files carrying the state, a fresh pass reruns the attempt that failed an hour ago, and a bare `while` loop keeps going after the work is finished. This chapter covers how to spend context as a budget, what goes in memory, and how the guarded Ralph script stops on the scorekeeper's word.

---

## The problem

Every pass adds tool output, errors and reasoning to the transcript. Left alone, the loop hits one of three walls:

1. **Context rot.** Working memory degrades as the transcript grows; the agent loses the thread.
2. **Context anxiety.** Near the limit, models wrap up early and declare done ([harness note 06](../../03-harness-engineering/notes/06-long-horizon-execution.md#the-problem)).
3. **Session end.** The process stops, and the next one starts blank.

All three have the same fix: **progress lives in files, not in the context window.**

---

## Context is a budget

Anthropic's *Effective Context Engineering* treats context as a finite resource with diminishing returns: every token you add competes for the model's attention. The loop move:

> **Feed each pass the smallest set of high-signal tokens the next step needs.**

In practice:

- **Just-in-time retrieval.** Keep paths and IDs in context; load the file when the step needs it, not before.
- **Compact inside the loop**, not after it. Each pass ends by distilling what it learned and dropping raw output that has been acted on (the `compact context` line in the [skeleton](02-loop-shapes.md#the-canonical-skeleton)).
- **Offload big outputs.** Keep the head and tail of a long log in context and write the rest to a file.
- **Push heavy reads into sub-agents** so only their summaries come back ([note 04](04-building-blocks.md#sub-agents-separation-of-concerns)).

Depth: [02-context-engineering/notes/03 budgeting](../../02-context-engineering/notes/03-budgeting-the-window.md), [05 compaction](../../02-context-engineering/notes/05-compression-compaction.md).

The same budget discipline applies past tokens: a long-running research-agent loop also spends GPU-hours, and nothing in the harness tracks that the way it tracks context. ComputeWise ([arXiv:2611.31027](https://arxiv.org/abs/2611.31027) (Pakhomov et al., 2026-11, preprint)) measures this directly: pooled over 148 runs across nine GPU-scheduling tasks with no scheduling help, agents spent **52% of GPU time on needed work, 22% on unneeded work and 26% idle**. The headline example: one agent (Opus 5.5), picking among many optimizer candidates with no help, ran 19.0 hours at 93% GPU utilization — busy the whole time, but 4.8x a careful hand-built schedule that took 4.0 hours, turning a roughly $2 token cost into about $520 of GPU time at $6.88/H100-hour. High utilization tracked poorly with efficiency generally: of 24 runs that were at least 90% busy, 16 still ran 1.25x or worse versus the comparison schedule. Cheap fixes mostly failed: a one-line "be fast" prompt reduced idle time without fixing the waste, while a scheduling hint and an automatic scheduler reduced idle time but raised unneeded work instead (21% to 26% and 25%, on 14 runs with Haiku and Sonnet only), and across 36 fix-condition cells only 3 cut excess by half; a harness that gives the agent a cost-aware control loop did the real work, cutting the summed excess of median run times by about 90% for three Claude models and by 82% pooled across five models including GPT-6 Astra and GPT-6.1 Sol, at a harness token cost of $4.60–$14.89 per run for Opus (other models ranged $0.17–$182.62) far below the GPU-hours it freed. The tasks were deliberately selected for exhibiting this waste, so the baseline rates don't generalize to an arbitrary workload, and the harness was tuned on all nine tasks rather than held-out ones.

---

## Memory: three tiers, five fields

Memory is the set of notes the loop reads at the start of every session so it can resume without redoing work or repeating mistakes. Keep it **small**. A few precise notes beat a transcript.

**Three tiers** (KodeKloud), closest first:

| Tier | Holds | Read |
|---|---|---|
| **Now** | Current goal and current task | Every pass |
| **Recent** | The last few steps and their outcomes | Every pass |
| **Archive** | Full history | Only when needed |

**Five fields** for the "now" and "recent" tiers:

| Field | Purpose | Example |
|---|---|---|
| **Goal** | What done looks like, so the aim doesn't drift | `All tests in tests/auth/ pass` |
| **Last score** | Latest scorekeeper result | `41/47 passing` |
| **What was tried** | Recent attempts, *especially failures* | `Mocking the clock in test_expiry: no change` |
| **What is next** | The very next step, so the next pass starts fast | `Check token refresh path in auth/session.py` |
| **Waiting for a human** | Items that need a decision or sign-off | `Approve dropping the legacy cookie` |

The fields fit in one short file, `loop-state.md`, that every pass reads first and rewrites last. Keep it to "now" and "recent"; older entries move to the archive section at the bottom:

```markdown
# Loop state
Updated: 2026-10-30 14:05 · Pass: 7 · Status: in progress   # in progress / done / blocked / stopped

## Goal
All tests in tests/auth/ pass      # copied from the loop contract; if they differ, the contract wins
## Last score
41/47 passing · held-out: not run
## What was tried
- pass 7: mock the clock in test_expiry → no change → rolled back
- pass 6: fix refresh-token TTL → 38 → 41 → kept
## What is next
Check the token refresh path in auth/session.py
## Waiting for a human
- Approve dropping the legacy cookie (breaks sessions older than 30 days)

| Passes | Saved | Rolled back | Checker fails | Human interventions | Cost so far |
|---|---|---|---|---|---|
| 7 | 4 | 3 | 1 | 0 | $2.10 |

## Archive
<older "what was tried" entries; delete anything that no longer reflects the code>
```

The run-stats row is what the evolve loop reads later ([note 08](08-self-improving-loops.md#cadence-and-inputs)), and what tells you a loop is rolling back more than it saves.

"What was tried" earns its place. Without it, a fresh pass reruns the attempt that failed an hour ago.

A persistent wiki can sit between raw traces and the rules the agent follows. WikiSkill ([arXiv:2608.27454](https://arxiv.org/abs/2608.27454) (Tang et al., 2026-08, preprint)) keeps immutable traces, a wiki of root-cause pattern pages, and the skills themselves; a skill edit is accepted only if validation score strictly rises, and on rejection only the skills roll back while the wiki stays, so failed attempts stay as notes ("what was tried"). Removing the wiki and its maintainer from the skill proposer dropped the average over four benchmarks from 63.7% to 48.7% (Gemini-3.5-Flash, three runs, no per-run spread; the no-wiki arm also drops an analysis call). Letting the agent read the wiki during training rollouts lowered it to 60.9%. Across five models it beat three skill-evolution baselines by 3.3 to 12.0 points average, on small validation splits (10 to 40 tasks), with skills injected whole, so retrieval is untested.



### Context drift

Memory must stay current. If the code, schema or goal changed and the notes didn't, the loop acts on a stale picture with full confidence. That failure is **context drift**. Fix it by updating or invalidating the affected notes whenever the world changes, and by recording *when* each note was written so stale ones are visible.

---

## The Ralph loop

Geoffrey Huntley's original, in its smallest form:

```bash
while :; do cat PROMPT.md | claude -p; done
```

Each run starts with a fresh context. The prompt tells the agent to read the plan and progress files, do the next item, update the files and exit. The filesystem carries everything between runs. That one-liner is the whole idea of re-entrant loops.

What it lacks: a stop condition, a budget and a scorekeeper. A production version adds:

- an **iteration cap** and a **wall-clock or cost cap**
- a **done check** that runs the scorekeeper, not the agent's own claim
- a **stall check**: stop if the score hasn't moved in N passes
- a log line per pass

The core of it is the ratchet: run the agent, re-score, then roll back, save or count a stall.

```mermaid
flowchart LR
    A["agent pass<br/>fresh context,<br/>reads PROMPT.md + state"] --> B{"re-score"}
    B -->|lower| RB["git reset --hard<br/>stall += 1"]
    B -->|higher| SV["git commit<br/>best = now, stall = 0"]
    B -->|same| ST["stall += 1"]
    RB & SV & ST --> D{"done check<br/>(scorekeeper)"}
    D -->|pass| OK(["exit 0: success"])
    D -->|not yet| CAP{"stall, clock<br/>or iteration cap?"}
    CAP -->|no| A
    CAP -->|yes| ESC(["exit 1/2/3: escalate"])
```

A complete, guarded script (save it as `ralph.sh`):

```bash
#!/usr/bin/env bash
# Usage: SCORE_CMD='pytest -q | grep -Eo "[0-9]+ passed" | cut -d" " -f1' ./ralph.sh PROMPT.md
#   SCORE_CMD prints one bare number (higher is better) as its last line: here the passed-test count.
#   DONE_CMD (optional) exits 0 when the goal is met, e.g. DONE_CMD='pytest -q'. Unset, only the caps
#   and the stall check stop the loop (SCORE_CMD exits 0 whenever it prints a number, so it cannot double as one).
set -euo pipefail
PROMPT_FILE="${1:?usage: ralph.sh PROMPT.md}"
MAX_ITERS="${MAX_ITERS:-20}"; MAX_MINUTES="${MAX_MINUTES:-60}"; STALL_LIMIT="${STALL_LIMIT:-3}"
SCORE_CMD="${SCORE_CMD:?set SCORE_CMD}"; DONE_CMD="${DONE_CMD:-}"
AGENT_CMD="${AGENT_CMD:-claude -p}"; LOG="${LOG:-ralph.log}"

score() {   # one bare number, sign and exponent allowed; anything else stops the loop
  local out; out=$(bash -c "$SCORE_CMD" 2>/dev/null) || { echo "scorer broken" >&2; exit 1; }
  out=$(tail -1 <<< "$out")
  [[ $out =~ ^-?[0-9]+(\.[0-9]+)?([eE][-+]?[0-9]+)?$ ]] || { echo "scorer broken" >&2; exit 1; }
  echo "$out"
}
log()   { echo "$(date -u +%FT%TZ) $*" | tee -a "$LOG"; }

deadline=$(( $(date +%s) + MAX_MINUTES * 60 ))
best=$(score); stall=0; log "start score=$best"
for ((i = 1; i <= MAX_ITERS; i++)); do
  (( $(date +%s) > deadline )) && { log "STOP wall-clock cap"; exit 2; }
  $AGENT_CMD < "$PROMPT_FILE" >> "$LOG" 2>&1 || true   # fresh context every pass
  now=$(score)
  if awk "BEGIN{exit !($now < $best)}"; then           # worse: undo the pass
    git reset --hard -q HEAD && git clean -fdq; stall=$((stall + 1))
    log "pass=$i score=$now < $best ROLLED BACK"
  elif awk "BEGIN{exit !($now > $best)}"; then         # better: commit it
    git add -A && git commit -qm "ralph pass $i: $best -> $now" || true
    log "pass=$i score=$now SAVED"; best=$now; stall=0
  else
    stall=$((stall + 1)); log "pass=$i score=$now no change"   # no movement
  fi
  [[ -n $DONE_CMD ]] && bash -c "$DONE_CMD" >/dev/null 2>&1 && { log "DONE"; exit 0; }   # scorekeeper, not the agent
  (( stall >= STALL_LIMIT )) && { log "STOP stalled; escalate"; exit 3; }
done
log "STOP iteration cap; escalate"; exit 1             # a cap is not success
```

The bare one-liner keeps running after the work is finished; this one stops on the scorekeeper's word or a cap, and its `git log` is a list of validated improvements. Each exit has its own code, so whatever wraps the script can tell success (0) from a cap (1), the clock (2) and a stall (3).

Harnesses now ship this pattern: hooks catch the agent's attempt to finish and re-inject the prompt into a fresh context ([harness note 06](../../03-harness-engineering/notes/06-long-horizon-execution.md#ralph-loops)), and `/goal` does it as a built-in ([note 06](06-triggers-and-schedules.md#claude-code)).

---

## Initializer and worker

Anthropic's *Effective Harnesses for Long-Running Agents* splits long work into two roles:

- An **initializer** runs once: turns the task into files (a feature list, a progress log, scaffolding, an `init` script) and commits them.
- A **worker** runs every session: reads the progress log and git history, picks **one** unfinished item, implements and tests it, commits, updates the log, and exits cleanly.

Two rules from the essay that apply to any long loop:

- **One item per session.** Trying to do everything at once is how a session runs out of context halfway through a change and leaves the repo broken.
- **Leave the repo clean.** Every session ends in a state the next one can start from: committed, tests run, progress noted.

---

## Compaction vs reset

| | Compaction | Reset |
|---|---|---|
| How | Summarize the transcript in place | Clear the window; hand off through files |
| Good for | One long session | Multi-session or multi-day work |
| Risk | Summary-of-a-summary drift | Anything not written down is lost |

Loops lean toward **reset**, because the Ralph and initializer/worker patterns already keep state on disk. Details and the model-dependence of this choice: [harness note 06](../../03-harness-engineering/notes/06-long-horizon-execution.md#compaction-vs-context-reset).

For an optimization loop, a reset can drop even the history of what was tried. In Scaling Discovery Requires Forgetting ([arXiv:2610.20563](https://arxiv.org/abs/2610.20563) (Tan et al., 2026-10, preprint)), a team of four agents throws away every session and the whole candidate history three times per run, keeping only the best candidate and its score. Long sessions became anchored to their own past attempts. A single agent's edits shrank from about 100 lines to a few. On one kernel task, across three single-agent runs, 532 of 763 turns produced no candidate at all and used 66% of the spend. Starting from the same plateaued state on AHC014, **continuing gained 1.4% and forgetting gained 9.2% (±6.9), at about 60% of the cost** ($15.32 against $24.67). At equal spend across four tasks, the team with forgetting beat four parallel agents by 10% on average. The setup is one model (DeepSeek V4.1 Flash), three runs per task, and tasks that all have a numeric scorer. Most of the gain came from the first forget. This does not contradict the "What was tried" field above: that field stops a fresh pass from repeating a failure, while this loop restarts only from a scored best candidate.

---

## Pitfalls

- **The bare Ralph one-liner.** Symptom: it keeps running after the work is finished. Fix: add an iteration cap, a wall-clock or cost cap, a done check that runs the scorekeeper, a stall check and a log line per pass, as in `ralph.sh`.
- **Taking the agent's "done" in a Ralph loop.** Symptom: the loop stops on a claim. Fix: the done check runs the scorekeeper, never the agent's own claim.
- **Omitting "what was tried".** Symptom: a fresh pass reruns the attempt that failed an hour ago. Fix: record recent attempts in `loop-state.md`, especially failures.
- **A transcript for a memory.** Symptom: state files grow until every pass spends its budget reading them. Fix: keep the now and recent tiers in one short file, move older entries to the archive, and read that only when needed.
- **Context drift.** Symptom: the loop acts with full confidence on a schema or goal that changed. Fix: update or invalidate the affected notes whenever the code, schema or goal changes.
- **Compacting only after the loop.** Symptom: raw output that has been acted on stays in the window. Fix: each pass ends by distilling what it learned, and big logs keep only head and tail in context.
- **Doing everything in one session.** Symptom: a session runs out of context halfway through a change and leaves the repo broken. Fix: one item per session, leaving the repo committed, tested and noted.

## Try it

1. Fill in the five fields for a loop that has 41 of 47 auth tests passing and needs sign-off to drop a legacy cookie.

   <details><summary>Answer</summary>

   Goal: `All tests in tests/auth/ pass`. Last score: `41/47 passing`. What was tried: for example `Mocking the clock in test_expiry: no change`. What is next: the very next step, such as checking the token refresh path. Waiting for a human: `Approve dropping the legacy cookie`.

   </details>

2. Read the guarded `ralph.sh` above and list what stops it. Then say what `git log` tells you after a run.

   <details><summary>Answer</summary>

   The scorekeeper reporting done (exit 0), the iteration cap (1), the wall-clock cap (2) and a stall (3). Each exit has its own code, so a wrapper can tell success from the rest. `git log` is a list of validated improvements, because only passes that raised the score were saved.

   </details>

3. Your loop is the initializer/worker kind and spans four days. Choose compaction or reset, and say what must be on disk.

   <details><summary>Answer</summary>

   Reset, because the pattern already keeps state on disk and compaction drifts over repeated summaries. On disk: the feature list, progress log, scaffolding, `init` script and git history, since anything not written down is lost.

   </details>

## Interview checklist

| Prompt | Answer in one line |
|---|---|
| What three walls does a long-running loop hit? | Context rot, context anxiety and session end. All three have one fix: progress lives in files, not in the context window. |
| What's in a good loop memory? | Three tiers of now, recent and archive, and five fields: goal, last score, what was tried, what is next and what's waiting for a human. It stays small, because a few precise notes beat a transcript. |
| What is a Ralph loop, and what does it lack? | A bash loop that re-runs the agent with fresh context, with state on the filesystem. The bare form lacks a stop condition, a budget and a scorekeeper. |
| Compaction or reset for a loop? | Reset, usually. Ralph and initializer/worker already keep state on disk, and compaction risks summary-of-a-summary drift. Reset loses only what wasn't written down. |
| What do the initializer and worker each do? | The initializer runs once and turns the task into files. The worker runs each session, picks one unfinished item, implements and tests it, commits, updates the log and exits cleanly. |
| What is context drift, and why is it dangerous? | Notes that no longer match the code, schema or goal. The loop then acts on a stale picture with full confidence, so update notes when those change. |

## Next

[06-triggers-and-schedules.md](06-triggers-and-schedules.md): what starts a loop when you don't.
