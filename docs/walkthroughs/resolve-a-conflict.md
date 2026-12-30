# Walk-through: resolve a conflict

## What you will have at the end

One flagged contradiction settled the way the repo's rules require: the wiki page corrected, the conflict entry marked
resolved with a date and a reason, the `conflict` tag removed, and the lint count of blockers down by two (one entry,
one tagged page). You do this on a practice branch of your own clone, so nothing here changes the real wiki.

## What you need

- A clone of the repo and [uv](https://docs.astral.sh/uv/) installed (setup: step 1 of
  [ingest-a-source.md](ingest-a-source.md)). No API key, no Claude Code.
- A text editor.

Terms used below:

- **Conflict:** two sources that disagree about the same fact. The wiki never silently picks one. It records both in
  `data/wiki/_conflicts.md` and tags the affected page `conflict`, so a person decides.
- **Claim A / Claim B:** the two sides of an entry. A is what the wiki already said, B is what a newer source said.
- **Lint:** a health check of the whole wiki. Here, `uv run librarian wiki lint`. Output is ordered BLOCKER, then WARN,
  then NOTE. An unresolved conflict is a BLOCKER.
- **Frontmatter:** the block between the two `---` lines at the top of a page. The page's `tags:` line lives there.

## Steps

Run every command from the repo root, in a clone.

### 1. Make a practice branch

```bash
git switch -c practice-conflict
```

Expect `Switched to a new branch 'practice-conflict'`. You will throw this branch away at the end.

### 2. Find the open conflicts

```bash
uv run librarian wiki lint 2>&1 | grep -i conflict
```

Expect nine lines, four of them entries and five of them tagged pages:

```
[BLOCKER] _conflicts.md — open conflict: Conflict: Do sinusoidal and rotary position encodings extrapolate past the trained length? — 2026-11-19
[BLOCKER] _conflicts.md — open conflict: Conflict: Does distilled memory beat raw-record retrieval on LoCoMo? — 2026-11-09
[BLOCKER] _conflicts.md — open conflict: Conflict: Does multi-agent work among copies of one model match a single agent? — 2026-11-08
[BLOCKER] _conflicts.md — open conflict: Conflict: How far does HumanEval pass@k fall under EvalPlus's extra tests? — 2026-11-19
[BLOCKER] context/positional-encoding.md — tagged conflict (unresolved)
[BLOCKER] eval/evalplus-humaneval-plus.md — tagged conflict (unresolved)
...
```

The count will change as the owner resolves entries. Use the real list you get. The whole lint run ends with a line
such as `lint: 9 blockers, 53 warnings, 3 notes` (measured 2026-12-30 on a fresh clone; the warning count grows with the wiki) and exits with status 1 while any blocker remains.

This walk-through resolves the HumanEval entry, because it is short.

Unresolved entries sit under "Open Conflicts" at the top of `data/wiki/_conflicts.md`. To list them:

```bash
grep -n "Unresolved" data/wiki/_conflicts.md
```

### 3. Read both claims

Open `data/wiki/_conflicts.md` and find `## Conflict: How far does HumanEval pass@k fall`. An entry has the shape given
in [wiki-templates.md](../wiki-templates.md) (section "Conflict Entry"): Claim A with its page and source,
Claim B with its source, a note on how they differ, **Status**, **Impact** and sometimes **Would settle it**.

For this entry, A says pass@k falls by up to 19.3 to 28.9% across 26 models. B says up to 15% across 14 models. The
entry points out that B's maximum is lower than A's minimum, so the different model counts alone do not explain it.

### 4. Read the affected page and its sources

Open `data/wiki/eval/evalplus-humaneval-plus.md`. Its `sources:` list names the two files each claim came from. **Those
files are in `data/raw/`, which is not in git, so you will not have them.** What to do about that:

- In a real resolution, you need the sources. The owner has them. Without them, read the original papers named in the
  page's text (Liu et al. for A; the Fan et al. survey for B) from their publishers, and do not decide from the wiki
  alone.
- For this practice run, use what the page and the entry already say: B is reported second-hand by a survey that does
  not say which EvalPlus version it cites.

The repo rule behind this ([CLAUDE.md](../../CLAUDE.md), "Conflict Handling"): never overwrite a claim silently, and
never resolve by guessing. If you cannot settle it, leave it open and fill in **Would settle it**.

### 5. Decide, then edit the page

For the practice run, decide: **Claim A stands**, because B is second-hand. In
`data/wiki/eval/evalplus-humaneval-plus.md`:

1. In the frontmatter, delete `conflict` from the tags: `tags: [eval, code, reference, conflict]` becomes
   `tags: [eval, code, reference]`.
2. Set `updated:` to today's date.
3. In the paragraph under `## How a survey cites it`, replace the sentence that ends "and is flagged as an unresolved
   conflict" with one that states the outcome and the reason, for example: "Resolved 2026-12-26: the survey reports it
   second-hand and names no EvalPlus version, so the first-hand 19.3-28.9% (self-reported) is the figure to quote."

Keep both sources in `sources:`. The resolution cites both.

### 6. Mark the entry resolved

In `data/wiki/_conflicts.md`, in the same entry, replace the line `**Status:** Unresolved` with:

```markdown
**Status:** Resolved — 2026-12-26
**Resolution:** Claim A stands. Claim B is second-hand and names no EvalPlus version, so it is not a measurement of the same thing. Updated [[EvalPlus and HumanEval+]] to quote Claim A and say why the survey figure differs.
```

Use today's date. Leave the rest of the entry, including Impact, as it is: entries are never deleted.

### 7. Run lint again

```bash
uv run librarian wiki lint 2>&1 | grep -i "conflict\|^lint"
```

Expect the HumanEval entry and the `evalplus-humaneval-plus.md` page gone from the list, and the final line to read
`lint: 7 blockers, 53 warnings, 3 notes` (two fewer blockers than before; the warning count is whatever step 2 gave).

**If the page is still listed,** the `conflict` tag is still in its frontmatter. **If the entry is still listed,**
the status line must start exactly `**Status:** Resolved`.

### 8. Throw the practice away

```bash
git diff --stat          # shows the two files you changed
git restore data/wiki/_conflicts.md data/wiki/eval/evalplus-humaneval-plus.md
git switch -
```

Do not commit the practice edit. The verdict in step 5 is an example, reached without the raw sources.

## With Claude Code

`/ingest resolve` does steps 3 to 7 interactively: it shows each open conflict, reads the page and the sources, asks you
which claim is right, then makes the edits. It is described in
[.claude/skills/ingest/SKILL.md](../../.claude/skills/ingest/SKILL.md). The decision stays yours. The full rules for
how conflicts are found and what lint checks are in [wiki-health.md](../wiki-health.md).

## If a step fails

| Symptom | Cause | Fix |
|---|---|---|
| `grep` prints nothing in step 2 | Every conflict is already resolved | Nothing to practise on: add a test entry from the template in [wiki-templates.md](../wiki-templates.md) |
| Lint count does not drop | Tag or status line not matched exactly | See step 7 |

## How long it took

The agent run, on 2026-12-26 on a Mac laptop, took under 5 minutes of wall-clock time for steps 1 to 8 with a warm uv
cache, most of it reading the entry and the page. `wiki lint` itself ran in 1.4 s in a clone with no `data/raw/` folder
(warm cache). The edits were made by a script, not by hand in an editor, so allow 10 minutes.

## Where people got stuck

| Date | Who | Step | What happened |
|---|---|---|---|
| 2026-12-26 | Agent run from a tracked-files-only clone (does not count as the human record the issue needs) | Steps 1 to 7 run; step 8 not run (the clone was kept for inspection) | Blockers went from 9 to 7 as described. The raw source files named by the entry were absent, so the verdict was reached from the page text only. The "Open Conflicts" heading said `None open` while four entries were unresolved. |
| 2026-12-30 | Agent run from a fresh `git clone` of main (34922ca5) with empty uv and Hugging Face caches, Apple M4 Pro, about 17 Mbps down. Accepted by the owner in place of a human tester (#283) | Whole page, steps 1 to 8 | End state reached: the tag came off, the entry was marked Resolved, blockers fell by two. The counts differ from the page: 10 blockers and 53 warnings before (page: 9 and 34), 8 after (page: 7). The extra line is a dead wikilink `[[Conflicts]]` on `mcp/a2a-agent-protocol.md`, which `grep -i conflict` also matches. Would have asked: nothing blocking; the extra blocker and the warning count were unexplained. |

Last agent run: 2026-12-26, tracked-files-only clone (a fresh `git clone --no-hardlinks` of main plus `uv sync`). Steps 1 to 8 all ran and matched the page (blockers 9 to 7, final line `lint: 7 blockers, 34 warnings, 3 notes`). The edits in steps 5 and 6 were made by script, and nothing was committed.

Back to the [index](README.md).
