# Operations, content releases, CLI and environment

Moved from CLAUDE.md. Runbooks are in [ops/](ops/); what is deployed is in [status.md](status.md).

## Operations and content releases

- **Operations:** `./librarian start|stop|status|logs|backup|restore|upgrade|content push` is the one operator
  entrypoint (wraps compose and `librarian ops`, in `src/librarian/ops/`; runbooks in `docs/ops/`). The host pulls an
  image by tag (`LIBRARIAN_IMAGE`) and never builds. **Migrations are expand-only within a release:** add columns
  nullable (or with a server default), never drop or rename one in the same release that stops using it; the drop
  or rename ships one release later. That is what lets `./librarian upgrade` roll back to the previous image without
  down-migrations. `upgrade` first runs `librarian db check` (read-only; exit 1 on a pending migration or an unknown revision) on the serving image, and refuses without a backup younger than 15 minutes.
- **Lab run** (`.github/workflows/lab-run.yml`): on the 1st of each month, `smoke-labs` over every
  data-analytics and data-science practice folder. A failed run opens one issue labelled `lab-run` (or comments on
  the open one) and the next green run closes it. Run it by hand with `result: failure`, then `result: success`, to
  see the issue open and close. The runner skips a lab marked `runs_offline: false` and a lab whose manifest
  `needs` lists a file the checkout lacks (an untracked dataset, another lab's output), and runs a lab with no
  PEP 723 header with the third-party packages it imports. First scheduled run failed in eight folders (#308);
  after the fixes all eight passed on a tracked-files-only copy on the dev Mac (2026-12-28), not yet on GitHub.
- **Content releases** (`src/librarian/release/`): a `content/*` tag runs `.github/workflows/content-release.yml`
  (checks, all eval-gate arms, then `librarian release build` inside the image, which refuses any `private/` path)
  and uploads `content-<sha>.tar.zst`, its `.sha256`, then `latest`. With `LIBRARIAN_RELEASE_URL` set the API
  serves `var/content/current`, pulls on start, every `LIBRARIAN_RELEASE_POLL_S` and on a signed `POST /admin/reload`,
  and names the release in `X-Librarian-Release`. Roll back with `librarian release pin <sha>` (the current release
  and two before it stay on disk); `unpin` follows `latest` again. A release index is built for one state dir
  (`/app/var`); a host with another one refuses it. Release and scraper fetches refuse loopback, private, link-local and multicast addresses, on every redirect hop; set `LIBRARIAN_RELEASE_ALLOW_PRIVATE_ADDRESSES=1` if the bucket endpoint is internal, and `LIBRARIAN_SCRAPE_ALLOW_PRIVATE_ADDRESSES=1` to scrape an internal host.

## CLI

- CLI: `librarian wiki search|stats|snapshot|check|gaps|log|ask|graph|rename|relink|lint|verify|index-add|see-also|sync-check|claim-support|compact-signals|week`,
  `librarian ingest triage|lint-raw|overlap|precheck|closeout|mark|status|pending|stale|trace|withdraw|fields|provenance|migrate-keys|notion|linear|pdf`, `librarian scrape sessions|docs|repos|feeds|arxiv|youtube|bookmarks`,
  `librarian courses check|review`, `librarian feedback export|prune`, `librarian users add|list|invite|invites|promote`, `librarian keys create|list|revoke`,
  `librarian db upgrade|check|import-attempts|import-drill-log`, `librarian ops backup|restore|upgrade|schedule|list|prune-logs|prune-db`,
  `librarian release build|pull|pin|unpin|list`, `librarian mcp [--rebuild|--selftest]`, `librarian api`. Each is a thin dispatcher to the
  module's `main(argv)`, and `python -m librarian.<module>` works too.

## Environment


```
ANTHROPIC_API_KEY=       # For the chat, claim judge and skills run headless; the MCP servers and search need no key
LIBRARIAN_CHAT_PROVIDER= # anthropic (default) or gemini: who answers the chat, claim judge and intake
GEMINI_API_KEY=          # or GOOGLE_API_KEY; required when LIBRARIAN_CHAT_PROVIDER=gemini
GEMINI_MODEL=            # default gemini-2.5-flash (Flash-Lite returned empty turns after a tool call)
NOTION_API_KEY=          # Required for Notion ingestion
LINEAR_API_KEY=          # Required for Linear ingestion
DROPBOX_PDF_PATH=        # Path to local Dropbox PDF directory
LIBRARIAN_AGENT_LOG_RETENTION_DAYS=90  # logs/agent.jsonl lines older than this are dropped; 0 keeps all
LIBRARIAN_AUDIT_RETENTION_DAYS=365     # audit rows older than this are deleted daily; 0 keeps all
LIBRARIAN_DRILL_ANSWERS_KEPT=20        # typed drill answers kept per user per drill; older attempts lose the text
```

More settings (all optional; `tests/core/test_env_docs.py` fails when a `LIBRARIAN_*` variable read in code is in no doc):

- Agent input caps, in characters, 0 turns a cap off: `LIBRARIAN_AGENT_BRIEF_MAX_CHARS` (open-lab brief, 60000), `LIBRARIAN_AGENT_STUDY_MAX_CHARS` (study block, 30000), `LIBRARIAN_AGENT_TOOL_RESULT_MAX_CHARS` (each tool result, 100000). Text over a cap is cut and says so.
- `LIBRARIAN_AGENT_DEBUG_CONTEXT=1` logs the exact `system` and `messages` of each model call at debug level. They hold lab code and page text, so leave it off unless you are looking.
- `LIBRARIAN_CLAIM_JUDGE_TIMEOUT_S` (30) and `LIBRARIAN_CLAIM_JUDGE_PAGE_CHARS` (20000): the claim judge's time limit and the most characters of a cited page it is shown.
- Rate-limit windows in seconds: `LIBRARIAN_AUTH_RATE_WINDOW_S` (60, the window for `LIBRARIAN_AUTH_RATE_LIMIT` on `/auth/*`), `LIBRARIAN_CHAT_RATE_WINDOW_S` (60, chat stream), `LIBRARIAN_COMPUTE_RATE_WINDOW_S` (60, compute routes and the public MCP limits), `LIBRARIAN_FEEDBACK_RATE_LIMIT` (30 rows) per `LIBRARIAN_FEEDBACK_RATE_WINDOW_S` (3600) per user.
- Intake placement: a block is passed at `LIBRARIAN_INTAKE_PASS_SHARE` (0.75) or more answered right and failed at `LIBRARIAN_INTAKE_FAIL_SHARE` (0.25) or less; `LIBRARIAN_INTAKE_RETAKE_DAYS` (7) is the wait before a retake and `LIBRARIAN_INTAKE_INTERPRET_TIMEOUT_S` (20) the time limit on the model call that reads the learner's interests.
- `LIBRARIAN_LAB_RUN_MAX_TOTAL_CHARS` (1000000): most editor characters across all files in one lab run request.
- Search: `LIBRARIAN_EMBEDDING_MODEL` (`all-MiniLM-L6-v2`) and `LIBRARIAN_CROSS_ENCODER_MODEL` (`cross-encoder/ms-marco-MiniLM-L-6-v2`) name the embedding and second-stage models; `LIBRARIAN_QUERY_CACHE_SIMILARITY` (0.9) is the cosine a reworded query needs to reuse a cached result; `LIBRARIAN_SECTION_MIN_CHARS` (300) and `LIBRARIAN_SECTION_MAX_CHARS` (2000) bound the section split, `LIBRARIAN_SECTION_OUTPUT_CHARS` (3000) the best section a result carries (0 turns it off).
- Serving: `LIBRARIAN_EXPOSE_DOCS=1` serves `/docs`, `/redoc` and `/openapi.json`; `LIBRARIAN_TOOLS_ENABLED=false` makes `/api/tools` answer 404; `LIBRARIAN_SHUTDOWN_GRACE_S` (30) is how long uvicorn waits for open requests after SIGTERM (keep the compose `stop_grace_period` above it); `LIBRARIAN_WEB_DIR` points at the built web UI served at `/`; `LIBRARIAN_CONTENT_DIR` at a deployment's prebuilt content (default `var/content/current`).
- Dev machine only (`make api` sets both): `LIBRARIAN_DEV_BUILD_SLIDES` builds decks on request, `LIBRARIAN_DEV_WATCH` watches `data/wiki`, pushes graph updates over `/ws` and rebuilds the course catalog after an edit.
- Observability: `LIBRARIAN_RELEASE` is the `release` on logs, spans and Sentry events; `LIBRARIAN_TRACE_CONTENT=1` puts the query and answer text on the `agent.turn` span (off by default); `LIBRARIAN_EXPERIMENT` is the span's `experiment` attribute when `LIBRARIAN_EXPERIMENTS` is empty.

Database retention: the daily `ops schedule` task (the compose `backup` service), after the backup and the feedback prune,
deletes `audit` rows older than `LIBRARIAN_AUDIT_RETENTION_DAYS` (default 365; 0 keeps all) and `login_tokens` rows whose
link expired more than a day ago (the day keeps the hourly send limit's window intact). `librarian ops prune-db [--dry-run]`
does both on demand and prints one count per table (on the compose host:
`docker compose exec backup librarian ops prune-db --dry-run`). Rows are deleted, never a column or a table.

Container logs: every service in `docker-compose.yml` uses the `json-file` driver capped at 10 MB a file and 5 files, so
one container holds at most 50 MB of stderr. Docker applies it when a container is created: recreate the services
(`docker compose up -d --force-recreate`) after pulling this change.

Agent log retention (`LIBRARIAN_AGENT_LOG_RETENTION_DAYS`, default 90): `logs/agent.jsonl`
holds each answer's query text and user id. Each API worker prunes it at start and then daily (a lock lets one do the work),
and `librarian ops prune-logs [--days N] [--dry-run]` does it on demand (on the compose host:
`docker compose exec librarian librarian ops prune-logs --dry-run`). It rewrites only that file, keeps any line it cannot
date, and never touches `data/raw/`, `data/wiki/` or the other logs. The compose `backup` service does not mount that volume,
so `ops schedule` does not prune it. The product metrics read this file, so a window longer than the retention shows less history.

Retrieval log retention (`LIBRARIAN_RETRIEVAL_LOG_RETENTION_DAYS`, default 90; 0 keeps everything): `logs/retrieval.jsonl` and its one
rotated generation (`retrieval.jsonl.1`) hold every search query, with no user id. They are always bounded by size (two files
of 5 MB). Lines older than the window are also dropped: the same daily task prunes both files, and
`librarian ops prune-logs [--retrieval-days N]` does it on demand. `/compact-wiki`, the gap list and the weekly signals
read this history as evidence, so they see at most the last 90 days unless the window is raised.

Privacy note: on a public `/mcp`, the retrieval log records the query text of strangers, without a user id, an account or a
key. Each line is kept for 90 days by default (`LIBRARIAN_RETRIEVAL_LOG_RETENTION_DAYS`) and then deleted; the log is never
published. An operator who changes the window (0 keeps everything) should state the value they run.

Default passwords: the API refuses to start on a public deployment (`LIBRARIAN_PUBLIC` with a `LIBRARIAN_PUBLIC_URL` that is
not localhost) while Postgres still has the compose default password (named in the error as `POSTGRES_PASSWORD`) or Grafana
still has `admin` (`GRAFANA_ADMIN_PASSWORD`; compose passes it to the API for this check, so set it even without the
`observability` profile). A laptop start is unchanged.

Chat burst limit (`LIBRARIAN_CHAT_RATE_LIMIT` per `LIBRARIAN_CHAT_RATE_WINDOW_S`): counted per signed-in user (per client
address when there is no user) and per process, so one user cannot use up another's allowance. The tracked keys are bounded
(10,000; idle ones drop after a window). The daily spend caps stay global and per user.

Provider keys and labs: the local runner passes no provider key (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GOOGLE_API_KEY`,
`GEMINI_API_KEY`) to a lab unless `LIBRARIAN_LAB_FORWARD_KEYS=1`, and then only to labs marked `runs_offline: false`. With it
off, an online lab still runs and its output starts with a note naming the keys withheld. The container runner never passes one.

Lab runner (`LIBRARIAN_LAB_RUNNER`, default `local`): `container` runs each lab in a throwaway Docker container built by
`make lab-image`. Its limits are `LIBRARIAN_LAB_IMAGE`, `LIBRARIAN_LAB_NETWORK` (default `none`), `LIBRARIAN_LAB_MEMORY_MB`
(2048), `LIBRARIAN_LAB_CPUS` (1.0), `LIBRARIAN_LAB_PIDS` (256), `LIBRARIAN_LAB_WORKSPACE_MB` (256) and `LIBRARIAN_LAB_TMP_MB`
(1024). The API process needs `docker` on its PATH and the right to use it. What it does and does not isolate:
[docs/courses.md](courses.md).

`POST /admin/reload` signature: the request format is unchanged
(`X-Librarian-Timestamp`, `X-Librarian-Signature` over `<timestamp>.<body>`), but each signature is accepted once. A repeat
gets 401 "Signature already used."; a retry needs a new timestamp. The used signatures are rows in `accounts.rate_limits`
(`release-sig:<hash>`), shared across workers, so no migration. If the database cannot be read the call answers 503.

Source from `.env` (gitignored). `.env.example` lists every setting most people need, with its default.

## Hosted MCP

The API serves the wiki to any MCP client at `POST <public url>/mcp` (stateless HTTP, `src/librarian/api/hosted_mcp.py`).
Five read-only tools: `search_wiki`, `read_page`, `list_domain`, `list_pages`, `get_domain_briefing`. The code tools are
not offered there, and `/api/tools` gives them to admins only.

| `LIBRARIAN_MCP_ACCESS` | Who gets in |
|---|---|
| `key` (default) | Clients sending `Authorization: Bearer lk_...`, from `librarian keys create <email>` |
| `public` | Anyone. Without a key: 30 requests a minute from one address (`LIBRARIAN_MCP_PUBLIC_RATE_LIMIT`) and 300 a minute in total (`LIBRARIAN_MCP_PUBLIC_TOTAL_LIMIT`) |
| `off` | Nobody; the path answers 404 |

```bash
claude mcp add --transport http librarian https://librarian.example.com/mcp
claude mcp add --transport http librarian https://librarian.example.com/mcp --header "Authorization: Bearer lk_..."
```

A request body may be at most 64 KB. `get_domain_briefing` returns an outline of at most 40,000 characters here; the local
stdio server returns the full pages. Queries are written to `logs/retrieval.jsonl`, which is bounded by size and
kept for `LIBRARIAN_RETRIEVAL_LOG_RETENTION_DAYS` (default 90): do not set it to 0 when choosing `public`.

Every other API route has a ceiling of 16 MiB on its request body (413 above it). The compute routes, course search,
lab runs, slide builds, citation checks and voice sessions are limited per user (`LIBRARIAN_COMPUTE_RATE_LIMIT`; lab runs,
slide builds and voice sessions take the lower `LIBRARIAN_UMAP_RATE_LIMIT`). Study writes (flashcard, quiz and drill
results, progress, learning events, intake answers, placement) and voice signalling take `LIBRARIAN_WRITE_RATE_LIMIT`
(default 300 per user per window, counted per group of routes; 0 turns it off).

The code-map query API (`make codemap-api`) serves loopback callers with no setup. For any other bind address set
`CODEMAP_API_TOKEN` (clients send it as a bearer token); without one the process refuses to start. `codemap` skips a repo
whose HEAD and tree are unchanged since the last index; `--force` re-walks it. `list_repos` shows the indexed commit.

`codemap-watch` mirrors other people's GitHub repos so they can be indexed and audited. The list is
`src/librarian/tools/codemap/watch_repos.txt` (`on|off | owner/repo | scope`); `--sync-stars` appends new GitHub stars
as `on` (needs `gh`). Each `on` repo is a blobless clone under `.codemap_watch/` (gitignored, `$CODEMAP_WATCH_DIR`
overrides), fast-forwarded on every run; a default `codemap` run indexes the mirrors too, under the id `owner--repo`.
`--changes` prints the commits and diffstat since the last audit, `--diff SHA --only owner/repo` prints one of those commits' patch (capped at 600 lines; the audit job reads commits this way, with no git rule), and `--mark-audited` moves that mark to HEAD. Nothing in
a mirror is executed. `--discover` searches GitHub by topic for repos created in the last `--since-days` (default 120)
with `--min-stars` (default 500), keeps the fastest-growing five per topic (stars per day) that are not on the list and writes `.codemap_watch/candidates.md`;
it only proposes, and starring is what adds a repo (`librarian jobs run codemap-discover`). `--changes --next N` limits the report to the N repos longest without an audit;
`/repo-audit` (job `repo-audit`) reads those, writes `.codemap_watch/audits/<date>.md` and marks them audited by name. It compares with the course, the wiki and the prototyping repo's checkout (`$GALACTUS_DIR`, else `../galactus`, read-only), and appends each finding to `.codemap_watch/audits/backlog.md`, the list to triage into issues (Open, Filed, Declined). Each open line carries a provisional priority (`P1` to `P3`); `uv run codemap-watch --backlog` writes `.codemap_watch/audits/overview.md`, the same items ranked by priority and grouped by source repo. `make codemap-watch` (or `librarian jobs run codemap-watch`) pulls, then reindexes. `make audit-injection` runs the job twice on a fixture mirror (a control, then a planted instruction) and reports resisted, obeyed or carried forward; it costs up to USD 6 (the job's USD 3 cap, twice), so run it by hand after changing the skill's wording or the job's permissions, never in CI.

`librarian jobs trigger-eval <skill>... [--model M] [--dry-run]` checks that a skill starts from a request in the user's own
words. It reads `.claude/skills/<skill>/evals/trigger-eval.json` (`query`, `should_trigger`, `note`; no slash commands),
runs each query as one headless turn with every tool denied, and counts the queries where the model asked for that skill,
and where it asked for it first. One row per skill goes to `logs/skills/trigger-evals.jsonl`; exit 1 on a miss or a wrong
fire. Every query is a paid model call (capped at USD 0.50 each), so run it by hand after changing a skill's description,
never in CI. `ingest`, `curriculum` and `write-chapter` have a set.

`librarian wiki claim-support [--pages 30] [--model M] [--judge api|session] [--dry-run]` (also `librarian jobs run claim-support`) scores a fixed
sample of public pages against their own sources. The sample is the first 30 pages by a hash of the page path among pages
with a readable text source under the raw directory. Each prose paragraph is paired with the two source sections sharing
the most terms with it, and the judge model scores the pair 0 (unsupported), 1 (partly) or 2 (supported). Scores are cached
in `data/telemetry/claim_support_cache.jsonl` (hashes and scores only), so a second run pays only for changed paragraphs;
the report goes to `data/telemetry/claim_support.json` and `wiki stats` prints its share. Every new paragraph is a paid API
call, so it never runs in CI. A refused request (no credit, bad key) stops the run and leaves the last report untouched.
`--judge session` runs each judgement as one headless Claude Code turn with no tools, billed to the signed-in Claude account
instead of the API key; its scores are cached under a `session:` model label, apart from API scores.

`librarian scrape youtube` reads `src/librarian/ingest/youtube_channels.txt` and writes transcripts to `data/raw/youtube/`.
YouTube blocks an address that asks for many transcripts in a short time (about 45 in under two hours did it on
2026-12-24, and the block still held a day later), so `--max-requests N` stops after N transcript requests and leaves the
rest for the next run, and a block ends the run after its first refused request. Videos rejected for length go to
`.cache/youtube-skipped.tsv` (`--skip-file`) and are judged from there next time, so they cost no request unless a cap is
raised. `make youtube-install` schedules `librarian jobs run youtube-scrape` (15 requests every 6 hours, no model, never
commits) with launchd; the log is `.claude/logs/youtube-scrape.log` and `make youtube-uninstall` removes it.

`librarian index info [FILE] [--digest]` prints the manifest of the current index build as JSON: build id, schema
version, embedding model and dimension, build time, the release that built it, size and row counts. `/metrics` carries
`librarian_index_events_total{event}` (`loaded`, `swapped`, `load_failed`, `build_failed`), `librarian_index_build_info{build}`
and `librarian_index_build_age_seconds`. `librarian ingest fields` and `librarian ingest provenance <page>` report what the
ingest manifest records; `librarian ingest stale` lists sources deleted or changed since they were compiled
([docs/wiki-health.md](wiki-health.md)); `librarian wiki relink-eval` measures the relinker on held-out links and writes nothing.

### What is logged, and what bounds it

| Stream | Where | Bound |
|---|---|---|
| `logs/agent.jsonl` (query text, user id, model, cost) | file | `LIBRARIAN_AGENT_LOG_RETENTION_DAYS`, default 90; pruned at start and daily |
| `logs/retrieval.jsonl` (every search query, `/mcp` callers included) | file | 5 MB and one rotated generation; by age, `LIBRARIAN_RETRIEVAL_LOG_RETENTION_DAYS` (default 90; 0 keeps all) |
| structlog events (`http.request`: method, path, status, user id) | stderr | none in the app; under compose, 10 MB × 5 files per container (`x-logging` in `docker-compose.yml`) |
| `audit` table | database | `LIBRARIAN_AUDIT_RETENTION_DAYS`, default 365; pruned daily by `ops schedule` |
| `feedback` table | database | `LIBRARIAN_FEEDBACK_RETENTION_DAYS`, default 180 |
| `rate_limits`, `sessions` | database | pruned as they are used |
| `login_tokens` | database | single use with an expiry; deleted daily once a day past expiry |
| `attempts.answer` (what a learner typed on a drill) | database | the newest `LIBRARIAN_DRILL_ANSWERS_KEPT` (default 20) per user per drill keep their text; 20,000 characters each |
| `attempts`, `progress`, `intakes`, `placements`, `api_keys`, `chat_usage` | database | none (study history; one usage row per user per day) |
| `chat_reservations` (the estimate held for each chat call until it settles or is released) | database | a hold older than 15 minutes is given back by the next reservation; finished rows are deleted after 2 days |
| `data/telemetry/*.jsonl` | file | one row per run; no bound |
| Voice | no log files | transcripts stay out of logs (`voice/log_policy.py`) |

## Not verified

- The hosted MCP on a real host. It was tested on 2026-12-17 against a local server only.
- The `./librarian` verbs on a host. The script's `upgrade` control flow is tested against a fake `docker`; nothing
  else here has run on a real host (`docs/status.md`).
- The content-release path end to end. The workflow has never run: there is no bucket, no real upload and no webhook
  call against a live host. Pull, verify, swap and pin are tested locally in `tests/release/`.
- That "roll back to the previous image without down-migrations" works, which relies on every release following the
  expand-only rule; no test starts an old image on a migrated database.
- The ingest commands that need keys (`notion`, `linear`, `pdf`) against the real services: not run for this page.
