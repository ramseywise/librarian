# Walk-through: ingest a new source

## What you will have at the end

One saved source file in `data/raw/`, checked by the repo's safety scan (triage), and a clear idea of what the
compile step will do with it. The compile step itself needs Claude Code, so this page stops short of running it and says
exactly where.

## What you need

- A clone of the repo and [uv](https://docs.astral.sh/uv/) installed. Nothing else, and no API key for steps 1 to 5.
- For step 6 only: [Claude Code](https://docs.claude.com/en/docs/claude-code) signed in to a Claude account.

Terms used below:

- **Raw source:** a file you did not write that holds knowledge, such as an article or a meeting note. Raw sources live
  in `data/raw/`. That folder is **append-only**: you may add files, and you must never edit, rename or delete one that
  exists. If a source changes, save a new dated file next to it.
- **Wiki page:** a short Markdown page in `data/wiki/`. Claude writes them from raw sources, and each page lists its
  sources.
- **Ingest:** reading a raw source and turning it into linked wiki pages.
- **Triage:** a scan, with no model involved, that checks a raw file for secrets, contact details and duplicates
  before anything reads it.

## Steps

Run every command from the repo root.

### 1. Install

```bash
git clone https://github.com/ramseywise/librarian.git
cd librarian
uv sync
```

Expect `uv` to print a list of installed packages and exit without error. Check it worked:

```bash
uv run librarian --help
```

Expect a list of command groups starting `wiki:`, `ingest:`, `scrape:`. If you see `command not found`, install uv
first.

**If `uv sync` warns that `VIRTUAL_ENV` does not match the project environment,** that is your shell, not the repo.
Run `unset VIRTUAL_ENV` and try again.

### 2. Make a source

A clone has no `data/raw/` folder, because it is not in git. Create the folder for articles and one file in it. The
filename must be `YYYY-MM-DD-slug.md`, and the format is in [raw-formats.md](../raw-formats.md).

```bash
mkdir -p data/raw/articles
cat > data/raw/articles/2026-12-26-example-prompt-caching.md <<'EOF'
---
source_type: article
title: "Example: Why Prompt Caching Saves Money"
author: "Example Author"
url: https://example.com/prompt-caching
published: 2026-12-01
---

> "A cached prefix is billed at a fraction of the normal input price."

**Note:** Caching only helps when the start of the prompt stays identical between calls.
EOF
```

For a real source the date in the filename is the day you saved it. Keep this name here, so that the commands below
match. This one is an invented example. Do not ingest it for real: it would put a made-up
claim in the wiki.

### 3. Check the filename

```bash
uv run librarian ingest lint-raw
```

Expect:

```
✓ All raw/ filenames conform to YYYY-MM-DD-slug convention.
```

**If it prints `no raw tree at ...`,** you skipped step 2 or ran from the wrong folder. **If it lists a file as an
error,** rename that file (your own new one only) to the `YYYY-MM-DD-slug.md` form.

### 4. Triage the file

```bash
uv run librarian ingest triage data/raw/articles/2026-12-26-example-prompt-caching.md
```

Expect:

```
new       data/raw/articles/2026-12-26-example-prompt-caching.md  route=clear
triage: 0 unchanged, 0 duplicate, 1 to compile (1 clear, 0 strip, 0 decide, 0 stop)
terms: NONE LISTED, names unchecked
```

How to read it:

| Word | Meaning |
|---|---|
| `new` | Not seen before. The other states are `unchanged` (skip it), `duplicate` (same text under another path) and `changed` (an edited source, so its pages need updating). |
| `route=clear` | Nothing sensitive found. Other routes: `strip` (contact details: leave them out of the pages), `decide` (it names something on your sensitive-terms list), `stop` (a secret). |
| `terms: NONE LISTED` | You have no list of names to protect, so names were **not** checked. To add one, put one term per line in `data/wiki/private/_sensitive-terms.txt`. That folder is git-ignored. |

**If the route is `stop`,** the command exits with status 1. Do not ingest the file. Remove the secret from the source
before you save it (a new file, not an edit of an existing one) and triage again. To see it fail safely, save a test
file with a fake key line such as `sk-ant-api03-` followed by 40 letters somewhere outside `data/raw/`, then triage that
path. Expect `route=stop  secret:5` (the number is the line) and exit status 1.

### 5. See what is pending

```bash
uv run librarian ingest status
```

Expect:

```
Ingested: 0  Pending: 1  Wiki pages touched: 0
  PENDING  data/raw/articles/2026-12-26-example-prompt-caching.md  (0.3 KB)
```

`Pending` means the file is saved but no wiki page has been written from it.

### 6. Compile it (needs Claude Code; not run in this walk-through's test)

Open the repo in Claude Code and run:

```
/ingest data/raw/articles/2026-12-26-example-prompt-caching.md
```

Claude then follows the rules in [CLAUDE.md](../../CLAUDE.md) (the "Ingest Protocol" section) and the steps in
[.claude/skills/ingest/SKILL.md](../../.claude/skills/ingest/SKILL.md): it reads the source in full, writes or updates
pages in `data/wiki/`, links them both ways, flags any contradiction instead of overwriting, updates the index, checks
that no new page is an orphan, and records the file as ingested. It never commits. Step 7 checks what it did.

### 7. Check the result

After step 6 (these two run without a key):

```bash
uv run librarian wiki check
uv run librarian ingest status
```

Expect `wiki check` to end with `0 blocker(s)` and `ingest status` to show `Pending: 0`. To check the pages Claude
wrote, pass their paths to `uv run librarian wiki verify <page paths>`. It prints `FAIL` and exits 1 for a page with
no inbound link or no index line.

`uv run librarian wiki lint` is the fuller check. Once `data/raw/` exists it also looks for page sources that are not
on disk; a clone has almost none of them, so there it prints one note (`dead-source check skipped: ...`) and judges
no page. In the first test run, before that rule, the same command reported 2,102 false blockers.

## If a step fails

| Symptom | Cause | Fix |
|---|---|---|
| `no raw tree at ...` | No `data/raw/` folder | Step 2 |
| `route=stop`, exit 1 | A secret, or an environment value from this machine, in the file (the output names the variable, never the value) | Remove it, save as a new file, triage again |
| `terms: NONE LISTED` | No sensitive-terms file | Expected in a clone; see the table in step 4 |
| Claude Code stops you with `data/raw/ is append-only` | You asked it to change an existing raw file | Add a new dated file instead |

## How long it took

The agent run, on 2026-12-26 on a Mac laptop with `uv` already caching downloads (warm cache), took about 3 minutes from
clone to step 5, nearly all of it reading these docs and the first `uv sync`. Each `uv run librarian ...` command
after that took under 1 second (triage: 0.14 s). The `uv sync` alone was not timed separately. Step 6 was not run.
Allow 10 minutes the first time, and longer for step 6, which depends on the model.

## Where people got stuck

| Date | Who | Step | What happened |
|---|---|---|---|
| 2026-12-26 | Agent run from a tracked-files-only clone (does not count as the human record the issue needs) | Whole page, steps 1 to 5 and the `check` and `status` commands of step 7 | Steps 1 to 5 ran as written. Step 6 not run (needs Claude Code). A fresh clone has no `data/raw/`, so `ingest lint-raw` failed until step 2. After step 2, `wiki lint` reported 2,102 blockers about sources not on disk. |
| 2026-12-30 | Agent run from a fresh `git clone` of main (34922ca5) with empty uv and Hugging Face caches, Apple M4 Pro, about 17 Mbps down. Accepted by the owner in place of a human tester (#283) | Steps 1 to 5, the `stop` route check, `wiki check` from step 7 | All ran as written; every command under 5 s after `uv sync` (1 m 18 s). Step 6 not run (needs Claude Code), so `Pending: 0`, `wiki verify` and `wiki lint` of step 7 were not run either. Stuck: nowhere. Step 2 says to use today's date in the filename, but the later commands hard-code 2026-12-26. Would have asked: what `/ingest` changes in `data/wiki/`, since step 6 is only described. |

Last agent run: 2026-12-26, tracked-files-only clone (a fresh `git clone --no-hardlinks` of main plus `uv sync`). Ran: steps 1 to 5, the `stop` route check at the end of step 4 (exit 1, `secret:1`), and `wiki check` and `wiki lint` from step 7 (`0 blocker(s)`; lint 9 blockers, all open conflicts, with the dead-source note). Not run: step 6 (needs Claude Code), and the `Pending: 0` and `wiki verify` parts of step 7 (they depend on step 6).

Back to the [index](README.md). The owner's view of the same pipeline is in [ingest-workflow.md](../ingest-workflow.md).
