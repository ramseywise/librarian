# Operations, content releases, CLI and environment

Moved from CLAUDE.md. Runbooks are in [ops/](ops/); what is deployed is in [status.md](status.md).

## Operations and content releases

- **Operations:** `./librarian start|stop|status|logs|backup|restore|upgrade|content push` is the one operator
  entrypoint (wraps compose and `librarian ops`, in `src/librarian/ops/`; runbooks in `docs/ops/`). The host pulls an
  image by tag (`LIBRARIAN_IMAGE`) and never builds. **Migrations are expand-only within a release:** add columns
  nullable (or with a server default), never drop or rename one in the same release that stops using it; the drop
  or rename ships one release later. That is what lets `./librarian upgrade` roll back to the previous image without
  down-migrations. `upgrade` first runs `librarian db check` (read-only; exit 1 on a pending migration or an unknown revision) on the serving image, and refuses without a backup younger than 15 minutes.
- **Content releases** (`src/librarian/release/`): a `content/*` tag runs `.github/workflows/content-release.yml`
  (checks, all eval-gate arms, then `librarian release build` inside the image, which refuses any `private/` path)
  and uploads `content-<sha>.tar.zst`, its `.sha256`, then `latest`. With `LIBRARIAN_RELEASE_URL` set the API
  serves `var/content/current`, pulls on start, every `LIBRARIAN_RELEASE_POLL_S` and on a signed `POST /admin/reload`,
  and names the release in `X-Librarian-Release`. Roll back with `librarian release pin <sha>` (the current release
  and two before it stay on disk); `unpin` follows `latest` again. A release index is built for one state dir
  (`/app/var`); a host with another one refuses it. Release and scraper fetches refuse loopback, private, link-local and multicast addresses, on every redirect hop; set `LIBRARIAN_RELEASE_ALLOW_PRIVATE_ADDRESSES=1` if the bucket endpoint is internal, and `LIBRARIAN_SCRAPE_ALLOW_PRIVATE_ADDRESSES=1` to scrape an internal host.

## CLI

- CLI: `librarian wiki stats|snapshot|check|gaps|log|ask|graph|rename|relink|lint|verify|index-add|see-also|sync-check|compact-signals|week`,
  `librarian ingest triage|lint-raw|overlap|precheck|closeout|mark|status|pending|stale|trace|withdraw|fields|provenance|migrate-keys|notion|linear|pdf`, `librarian scrape sessions|docs|repos|feeds|arxiv|youtube|bookmarks`,
  `librarian courses check|review`, `librarian feedback export|prune`, `librarian users add|list|invite|invites|promote`, `librarian keys create|list|revoke`,
  `librarian db upgrade|check|import-attempts|import-drill-log`, `librarian ops backup|restore|upgrade|schedule|list|prune-logs|prune-db`,
  `librarian release build|pull|pin|unpin|list`, `librarian mcp [--rebuild]`, `librarian api`. Each is a thin dispatcher to the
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
`--changes` prints the commits and diffstat since the last audit and `--mark-audited` moves that mark to HEAD. Nothing in
a mirror is executed. `--discover` searches GitHub by topic for repos created in the last `--since-days` (default 120)
with `--min-stars` (default 500), keeps the fastest-growing five per topic (stars per day) that are not on the list and writes `.codemap_watch/candidates.md`;
it only proposes, and starring is what adds a repo (`librarian jobs run codemap-discover`). `--changes --next N` limits the report to the N repos longest without an audit;
`/repo-audit` (job `repo-audit`) reads those, writes `.codemap_watch/audits/<date>.md` and marks them audited by name. It compares with the course, the wiki and the prototyping repo's checkout (`$GALACTUS_DIR`, else `../galactus`, read-only), and appends each finding to `.codemap_watch/audits/backlog.md`, the list to triage into issues (Open, Filed, Declined). Each open line carries a provisional priority (`P1` to `P3`); `uv run codemap-watch --backlog` writes `.codemap_watch/audits/overview.md`, the same items ranked by priority and grouped by source repo. `make codemap-watch` (or `librarian jobs run codemap-watch`) pulls, then reindexes.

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
