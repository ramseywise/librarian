# Skills by product

Claude Code finds a skill only at `.claude/skills/<name>/SKILL.md`, one level deep, so the
directories stay flat and the grouping lives here. Invocation names are unchanged. A skill keeps
the judgement and the order; anything a script can decide is a `librarian` verb the skill calls.

## Wiki (compile, query and maintain `data/wiki/`)

| Skill | Calls these verbs |
|---|---|
| `ingest` | `ingest lint-raw`, `ingest triage`, `wiki index-add`, `wiki verify`, `ingest mark`, `wiki relink`, `wiki check`, `wiki log` |
| `learn` | the `ingest` verbs, scoped to `data/raw/web/`; `ingest pending` lists the queue files not yet compiled |
| `seed-kb` | `scrape sessions\|bookmarks`, then `ingest` |
| `lint` | `wiki stats --json`, `wiki lint` (also open conflicts, empty sections, stale suggestions; `--raw-coverage`; `--fix` for the mechanical fixes), `wiki check` |
| `query`, `write`, `challenge`, `quiz` | wiki search only; `wiki ask` records an unanswered question |
| `compact-wiki` | `wiki stats`, `wiki compact-signals` (age, size, inbound, retrievals, co-retrieval), `wiki relink` |
| `gaps` | `wiki gaps` |
| `wiki-weekly` | `wiki stats`, `wiki week` (trend, operations, open conflicts), `wiki snapshot`, `wiki check`, `wiki graph`, `wiki gaps`, `wiki log` |
| `wiki-graph` | `wiki graph` |
| `wiki-rename` | `wiki rename` |
| `wiki-sync` | `wiki sync-check` (read-only taxonomy audit); the skill adds the judgement and any colour fix |

## Course (author and review `data/courses/`)

`curriculum` (templated, below), `pillar`, `practice`, `review`, `slides`, `weekly`, `write-chapter`. Verbs: `courses check ...`,
`courses review ...`.

## Reading pipeline (templated)

`chapter`, `papers`, `readings` and `curriculum` are generated, not hand-kept: the canonical copy is the template
`.claude/skills/_shared/<skill>.md` (Claude Code ignores that folder, since it loads only `<name>/SKILL.md`),
rendered by `src/librarian/tools/skillsync.py` with the small `VARS` table in that file. `extract` is hand-kept.

- **Edit** the template, never a generated `SKILL.md`. Then `make skills-sync`.
- **Check** with `make skills-check` (also `tests/skills/test_shared_skills.py`): fails when a copy differs from its
  render.
- **Where steps run.** Everything runs from the repo root. The reading pipeline is `scripts/papers/` (`potw.py`,
  the ledger, `extract.py`, `figures.py`, `citegraph.py`); PDFs live in the library at `PAPERS_PDF_DIR`, and
  figures go to the gitignored `data/courses/private/<home>/assets/sources/images/`.
- **`extract`** drives `scripts/papers/extract.py`; the `source-reader` agent writes the extraction JSON.

## Build (agent projects, outside the wiki)

`adk-context`, `harness-audit`, `evals-bootstrap`, `codemap` (`codemap` entry point and the MCP
code-index tools).

`repo-audit`: reads the watched GitHub mirrors (`codemap-watch --changes --next 3`), compares them with the
course, the wiki and the indexed prototyping repo, and writes `.codemap_watch/audits/<date>.md`. It edits nothing else
and marks only the repos it read (`codemap-watch --mark-audited <names>`).

`present`: a brief to a one-off talk deck. Calls `librarian present` (the presenter tool: Claude writes the content, `build_deck`
renders it), then previews with the slides tooling.

## Provided elsewhere

`new-agent`, `fog` and `review-defense` show up in the skill list but are not in this repo's
`.claude/skills/`; they come from the global config or plugins.

## Unattended runs

`librarian jobs list` shows the jobs; `librarian jobs run <name>` runs one headless through the
Agent SDK with the same skills (`feeds-ingest` = scrape then `/learn`, `wiki-weekly`, `weekly`) and a
restricted tool list that excludes git commits and pushes. Run `librarian jobs run <name> --dry-run`
to print the prompt and tools without calling the model. Nothing is installed by the repo; the examples below are for you to adapt by hand.

Crontab (weekly wiki review, Mondays 08:00):

```
0 8 * * 1 cd /absolute/path/to/librarian && /opt/homebrew/bin/uv run --extra jobs librarian jobs run wiki-weekly >> logs/jobs.out 2>&1
```

launchd, `~/Library/LaunchAgents/com.example.librarian-wiki-weekly.plist` (load with `launchctl load`
yourself; this repo never does):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.example.librarian-wiki-weekly</string>
  <key>WorkingDirectory</key><string>/absolute/path/to/librarian</string>
  <key>ProgramArguments</key><array>
    <string>/opt/homebrew/bin/uv</string><string>run</string><string>--extra</string><string>jobs</string>
    <string>librarian</string><string>jobs</string><string>run</string><string>wiki-weekly</string>
  </array>
  <key>StartCalendarInterval</key><dict>
    <key>Weekday</key><integer>1</integer><key>Hour</key><integer>8</integer>
  </dict>
  <key>StandardOutPath</key><string>/absolute/path/to/librarian/logs/jobs.out</string>
  <key>StandardErrorPath</key><string>/absolute/path/to/librarian/logs/jobs.out</string>
</dict></plist>
```

Watched GitHub repos (no model, so no key needed): pull and reindex nightly, look for new repos weekly.

```
30 6 * * * cd /absolute/path/to/librarian && /opt/homebrew/bin/uv run librarian jobs run codemap-watch >> logs/jobs.out 2>&1
0 7 * * 1 cd /absolute/path/to/librarian && /opt/homebrew/bin/uv run librarian jobs run codemap-discover >> logs/jobs.out 2>&1
```

The audit does use the model (three repos a run, capped at $3): weekly works through the list in about five months,
so run it by hand for the repos you care about first (`/repo-audit owner/repo`).

```
0 9 * * 6 cd /absolute/path/to/librarian && /opt/homebrew/bin/uv run --extra jobs librarian jobs run repo-audit >> logs/jobs.out 2>&1
```

The agent needs `ANTHROPIC_API_KEY` (or a logged-in Claude Code) in the job's environment.
Each run appends a row to `logs/jobs.jsonl` (outcome, turns, cost, denied tool calls).

One run of a job at a time: a run holds `logs/locks/<name>.pid`, and a second start of the same job
exits 75 with "already running (pid)" and a `refused` row. A lockfile whose pid is dead is taken over
(`lock_takeover` row). If a recycled pid ever blocks a job, delete the file.

## Checks

`tests/skills/test_skill_contract.py` checks section order, description and output templates for
the contract skills offline. Each `evals/evals.json` holds trigger examples for the skill-creator
harness, which needs a model and is not run in CI.
