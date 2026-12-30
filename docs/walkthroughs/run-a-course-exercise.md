# Walk-through: run a course exercise

## What you will have at the end

One course exercise run on your own machine with no API key and no Docker: a table of 20 probability puzzles, each
answered two ways (by formula and by simulation). Then you will break it on purpose, see its built-in check fail, and
fix it. You will also know how to find other exercises.

## What you need

- A clone of the repo and [uv](https://docs.astral.sh/uv/) installed (setup: step 1 of
  [ingest-a-source.md](ingest-a-source.md)).
- Nothing else. The script declares its one dependency, `numpy`, and `uv run` installs it for you on first use.

Terms used below:

- **Course:** a folder in `data/courses/`, such as `data-analytics`. It holds modules, and each module holds notes,
  quizzes and a `practice/` folder.
- **Lab or exercise:** a runnable file in a module's `practice/` folder, listed in that folder's `manifest.yaml`.
  [courses.md](../courses.md) calls them labs. The web app can run them, but you do not need the app.
- **Monte Carlo simulation:** estimating a probability by running a random experiment many times and counting how often
  the event happens.
- **Closed form:** the exact answer from a formula.

## Steps

Run every command from the repo root.

### 1. Go to the exercise

```bash
cd data/courses/data-analytics/02-probability-and-statistics/practice
```

This module teaches probability. The notes the exercise goes with are in `../notes/`, listed in the manifest under
`demonstrates`: `02-probability-foundations.md` and `03-distributions-and-sampling.md`. Skim the second if you like.
You do not need it to run the file.

### 2. Run it

```bash
uv run probability_puzzles.py
```

The first run downloads numpy. Expect a table that starts and ends like this:

```
puzzle                                     exact   simulated      gap
P(condition | positive test)              0.1610      0.1585    1.5%
P(fraud | flagged)                        0.0902      0.0930    3.1%
...
P(win | switch), Monty Hall               0.6667      0.6673    0.1%
...
E[flips per fair bit], p=0.7              4.7619      4.7752    0.3%

All 20 simulations within 5% of the closed form.
```

Your `simulated` numbers should match these digits exactly, because the script fixes its random seed (`default_rng(7)`).
The `exact` column and the final line are what matter.

**If `uv` is not found,** install it. **If the run ends in a Python error about numpy,** your network blocked the
download: run `uv run probability_puzzles.py` again on a connection that allows PyPI.

### 3. Read one puzzle

Open `probability_puzzles.py` and find `# %% Monty Hall` (about line 61). It states the answer first, then checks it:
`record("P(win | switch), Monty Hall", 2 / 3, (car != pick).mean())`. The pattern is "say the closed form, then know how
to verify it in ten lines". Read three or four of the puzzles this way. The second line of each `record` call is the
answer you are meant to be able to give in an interview.

### 4. Break it on purpose

Near the top of the file, line 18 reads `N = 200_000  # simulated repetitions per puzzle`. Change it to:

```python
N = 2_000
```

Run it again:

```bash
uv run probability_puzzles.py
```

Fewer repetitions mean noisier estimates. Expect some gaps to grow and the script to stop with:

```
P(condition | positive test)              0.1610      0.1230   23.6%
...
AssertionError: a simulation is more than 5% from its closed form (23.6%)
```

(The `assertion` is on line 130: the file fails itself when any simulation is more than 5% off.) The rare event in the
first puzzle, a 1% condition, is the worst case: with 2,000 runs only about 20 are sick, so its estimate swings.

### 5. Fix it

Put `N` back to `200_000`, run again and expect the 20-row table and `All 20 simulations within 5% of the closed form.`
Now find the smallest `N` that still passes. This is the exercise: write down your `N` and why the 1% puzzle needs
more runs than the others. Because the seed is fixed, the answer is repeatable. Check yours with a different seed too,
by changing `default_rng(7)` to another number.

To undo all your edits at any point: `git restore probability_puzzles.py`.

## Finding other exercises

Every module's `practice/manifest.yaml` lists its exercises. Those that run with no key and no network have
`runs_offline: true`, and `verified_by` holds the command the authors ran:

```bash
cd ../../../../..                    # back to the repo root
grep -B8 'verified_by: "uv run' data/courses/*/*/practice/manifest.yaml | grep -E 'path:|runs_offline'
```

That lists the exercises with a recorded `uv run` command. On 2026-12-30 there were 74 such entries with `runs_offline: true` (67 on 2026-12-26). Run one with `uv run <file>` from its `practice/`
folder, as in step 2. Some are slow: in the same run `ch07_data_generating_process.py` took about 107 s and
`ch08_panel_data.py` about 151 s (cold cache, Mac laptop, through the command below), while `probability_puzzles.py`
took 6.7 s.

To run a whole folder and check every exercise in it:

```bash
make smoke-labs FOLDER=data-analytics/02-probability-and-statistics/practice
```

Expect `5 of 5 labs passed`: four Python files and the worked analysis `5-statistical-analysis.md`. The folder's
fifth Python file, `chartstyle.py`, is a helper module for the charts that the manifest marks `pattern: other`, so it
is not run. The run writes its charts to `data/courses/data-analytics/sources/images/`, which git ignores. The agent runs took 3 min 12 s with packages cached on 2026-12-26 (four labs then; the two slowest took 141 s and 192 s) and 2 min 32 s on 2026-12-30. The other kinds of practice (quizzes, flashcards,
drills) are in the web app: see "Practise with the courses" in the [README](../../README.md), which also needs Node.js.
How labs work, and which parts are not verified, is in [courses.md](../courses.md) under "Labs" and "Not verified".

## If a step fails

| Symptom | Cause | Fix |
|---|---|---|
| Different `simulated` digits | Edited seed or `N` | `git restore probability_puzzles.py` |
| `AssertionError ... more than 5%` | `N` too small | Step 5 |
| `uv: command not found` | uv not installed | Install uv |
| A lab asks for an API key or Docker | Its manifest says `runs_offline: false`, or it is a container-runner lab | Pick one with `runs_offline: true` |

## How long it took

The agent run, on 2026-12-26 on a Mac laptop, took about 3 seconds for step 2 once numpy was cached (2.5 s measured;
numpy was already in uv's cache, so a first run with a download will be longer) and the same for each rerun in steps 4
and 5. Reading the file and doing step 5 by hand: allow 20 minutes. The `make smoke-labs` run took 2 min 33 s, as above.

## Where people got stuck

| Date | Who | Step | What happened |
|---|---|---|---|
| 2026-12-26 | Agent run from a tracked-files-only clone (does not count as the human record the issue needs) | Steps 1 to 4 run; step 5 run for the restore of `N` only, not the search for the smallest `N` | Steps ran as written. `make smoke-labs` on the folder failed on the helper `chartstyle.py`, which the docs say is not a lab. |
| 2026-12-30 | Agent run from a fresh `git clone` of main (34922ca5) with empty uv and Hugging Face caches, Apple M4 Pro, about 17 Mbps down. Accepted by the owner in place of a human tester (#283) | Whole page | End state reached. `N = 2_000` failed exactly as the page shows; 20,000 and 50,000 also fail, 100,000 passes. Stuck: `cd ../../../..` landed in `data/`, not the repo root, so the manifest grep found nothing (fixed on this page the same day). The grep gave 74 `runs_offline: true` entries (page: 67). `make smoke-labs` ran 5 of 5 labs in 152 s (page: 4 of 4, about 3 minutes); the fifth is `5-statistical-analysis.md`. The run left an untracked `data/courses/data-analytics/sources/images/` folder. Would have asked: why 74 and why five labs. |

Last agent run: 2026-12-26, tracked-files-only clone (a fresh `git clone --no-hardlinks` of main plus `uv sync`). Ran: steps 1 to 5 (including the `N = 2_000` break, which failed with `23.6%` as written, and the restore), the manifest count (67 entries) and `make smoke-labs` (4 of 4 passed). Not run: the search for the smallest `N` and the different-seed check in step 5.

Back to the [index](README.md).
