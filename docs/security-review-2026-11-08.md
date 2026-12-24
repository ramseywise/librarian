# Security review, 2026-11-08

Scope: `src/librarian/api/` (routes, auth, CSRF, rate limits, middleware), `src/librarian/agent/` (chat loop, tools),
and the session/account code they depend on (`src/librarian/accounts/`). Method: read every route and its dependency,
trace each credential from cookie or header to a user, read each outbound HTTP and filesystem call, then fix the small,
certain issues with tests. This is a code review by the author's tooling, not a penetration test, and nobody else has
read it. Not reviewed: the frontend bundle beyond its Markdown renderers, the Caddyfile beyond what is noted, the
Docker image's OS packages, `src/librarian/tools/` (presenter, cartographer, slides: offline tools), and any host
configuration.

Severity: High = exploitable by an unprivileged outsider or breaks tenant isolation; Medium = needs a signed-in user or
a precondition, real impact; Low = hardening, limited impact; Info = a fact to keep in mind.

## Disposition of each finding

This table answers one question per finding: where does it stand today, and what single check would settle it? It was
written on 2026-11-17 by re-reading the code and tests named below, not by copying the review's 2026-11-08 status
column. The full analysis of each finding (location, mechanism, what the review decided) is unchanged in
"Findings in full" further down. Fifteen findings are listed: S1 to S13 from the original review, and two found on
2026-11-17 (S14 and S15).

Roadmap ids: the refactor roadmap (kept outside this repository) numbers
its librarian backend items LB1, LB2 and so on. LB2 is "rate-limit the compute routes", LB3 is "decide what the spend
cap does when the database cannot be read", and LB6 is "a safe outbound HTTP client for the scrapers". "Fix in
progress" means another change for that item was being written when this table was made; its code was deliberately not
read, so it is not claimed as fixed.

"Status.md" below means `docs/status.md`, which records what has been proven and how. No finding here has been checked
on a host, and CI on `main` has failed on every run since 2026-11-08 (status.md), so "fixed" means "fixed in the code on
disk with a test that exists", not "shown passing in a green CI run".

| Finding | Disposition | Decisive remaining check |
|---|---|---|
| S1: chat highlight step could confirm that a private page exists (glob in model-chosen page id) | Fixed. `_public_page_exists` in `src/librarian/agent/loop.py` now requires the id to match a plain-stem pattern and skips private pages; the test `test_highlight_never_confirms_a_private_page_or_takes_a_glob` exists in `tests/api/test_agent_loop.py`. | Run that test in a green CI run on `main`. The last green run is `0d071e20` (2026-11-08, status.md); later runs failed, and which test failed on the newest was not identified. |
| S2: sessions had no idle timeout and a session id planted before sign-in survived sign-in | Fixed. `src/librarian/accounts/sessions.py` expires sessions on idle time (`last_used_at`, `LIBRARIAN_SESSION_IDLE_DAYS`) as well as absolute age, and sweeps stale rows on creation. Tests are in `tests/api/test_auth.py`. | Run migration 0008 on a populated Postgres database and confirm an idle session is refused there. Status.md records only SQLite runs. Login's revoke-and-reissue was not re-read. |
| S3: no way to lock a user out; a demoted admin kept admin rights until the cookie expired | Fixed. `src/librarian/accounts/users.py` has `disabled_at` and a disable path. Tests are in `tests/api/test_auth.py`. | Same as S2: Postgres and migration 0008 on populated data. Also confirm by test that a role change ends sessions (not re-read here). |
| S4: indirect prompt injection through page text returned by chat tools | Mitigated, not solvable. `ToolSpec.read_only` defaults to true in `src/librarian/agent/tools.py` and no `read_only=False` appears under `src/librarian/agent/`. The content security policy at `src/librarian/api/security.py` limits `img-src` to `'self' data: blob:`. The prompt test `test_the_system_prompt_treats_page_text_as_data` exists. | None can close it, because a model can still be talked into a misleading answer. The standing check is: when a tool is added, confirm it is read-only, cannot fetch a URL, and excludes private pages. The chat-answer eval has never run against a real model (status.md). |
| S5: no rate limit on `/api/tools`, `/api/graph`, `/api/layout/umap`, `/api/edges/semantic` and `/api/graph/atlas` | Fixed on 2026-11-17 (roadmap LB2), not yet committed. `compute_rate_limit` in `src/librarian/api/security.py` is a dependency on the whole tools router, on `/api/graph`, on `/api/layout/umap` and, added later the same day, on `/api/edges/semantic` and `/api/graph/atlas` (each of those two has its own `semantic` and `atlas` budget under the same `LIBRARIAN_COMPUTE_RATE_LIMIT`); it counts per user across workers and fails open when the database cannot be reached. Every route named in S5 is now covered. | The limit was exercised only on SQLite in `tests/api/test_api_security.py` (including `test_atlas_and_semantic_edges_are_rate_limited_per_user`); run it once against Postgres on a host. |
| S6: per-minute chat burst limit is per process, so N workers allow N times the burst | Accepted. The `ChatLimiter` docstring in `src/librarian/api/security.py` says so and says the shared spend caps bound the cost. | Look at the spend metrics for burst abuse; revisit only if it shows. Nothing has been scraped by a real Prometheus yet (status.md). |
| S7: shared auth limiter fails open when the database is down | Accepted. `src/librarian/api/security.py` logs `auth.rate_limit_unavailable` with `fail="open"` and falls back to the per-process guard. | Confirm an alert exists on that log line or on database readiness. No alert has been configured outside the repo (status.md, Alerting row). |
| S8: `/admin/reload` HMAC can be replayed within 300 seconds and bad signatures are not throttled | Replay fixed on 2026-11-17, not yet committed; throttling of bad signatures not done. `src/librarian/api/routers/release.py` still checks the signature and a timestamp within `SIGNATURE_MAX_SKEW_S = 300`, and now accepts each verified signature once: `_claim_signature` records it as a row in `accounts.rate_limits` (key `release-sig:<sha256 of the signature>`, window 601 s, so it outlives the whole period in which the timestamp check would accept it), shared across workers, with no schema change. A repeat gets 401 "Signature already used."; if the database cannot be read the route answers 503 (fails closed, since without the record a replay cannot be told from a first use). Only signatures that verified are recorded, so unauthenticated callers cannot grow the table. The request format is unchanged, so the only caller found, the `content-release.yml` workflow's `curl`, needs no change (it sends one request with a fresh timestamp). Bad signatures are still not throttled beyond the app-wide limits; `auth_limiter` was not added. Tests: `test_a_replayed_signature_is_refused`, `test_a_bad_signature_is_not_recorded_as_used`, `test_the_replay_check_failing_refuses_without_error_text`, and the existing stale-signature case, in `tests/release/test_release.py`. | Decide whether to add `auth_limiter` to the failure path. The webhook has never been called against a live host (status.md); on a host, send one signed request twice and confirm 200 then 401, on Postgres. |
| S9: `LIBRARIAN_FORWARDED_ALLOW_IPS=*` trusts `X-Forwarded-For` from any peer | Accepted, and the precondition holds on disk. `docker-compose.yml` sets the variable to `*` and gives the `librarian` service `expose: "8000"` only; the only published ports on the `caddy` service are 80 and 443. | On a real host, confirm port 8000 is not reachable from outside. Not done. The local overlay (`docker-compose.local.yml`) publishes 8000 on 127.0.0.1 by design. |
| S10: agent log (`logs/agent.jsonl`) holds query text and user ids with no retention policy | Fixed on 2026-11-17, not yet committed. New setting `LIBRARIAN_AGENT_LOG_RETENTION_DAYS` (default 90, 0 keeps everything). `prune_agent_log` in `src/librarian/ops/logs.py` drops lines whose `ts` is older than the window, rewriting only `logs/agent.jsonl` through a temporary file and an atomic rename under a lock file; lines it cannot date are kept. Each API worker runs it at start and daily (`prune_agent_log_daily` in `src/librarian/api/main.py`), because the compose `backup` service does not mount the volume that holds the log, and `librarian ops prune-logs [--days N] [--dry-run]` runs it on demand. Nothing under `data/raw/` or `data/wiki/` is touched. Tests: `tests/ops/test_agent_log_retention.py`. Feedback rows (180 days) are a separate store. | On a host, run `docker compose exec librarian librarian ops prune-logs --dry-run` and confirm it sees the real log. A line appended in the instant between the prune's last read and the rename can be lost (accepted for telemetry). Whether 90 days is the right period is the owner's call; the product metrics read this file, so a longer metrics window than the retention shows less history. |
| S11: `/metrics` is outside app-wide auth | Checked. `src/librarian/api/prom.py` answers 404 unless `LIBRARIAN_METRICS_TOKEN` is set, and `docker/Caddyfile` answers 404 for `/metrics` from outside. | Request `/metrics` through the real Caddy on a host. Status.md: "`/metrics` behind Caddy never tried". |
| S12: some secret settings have no `<NAME>_FILE` form | Documented. `src/librarian/config.py` defines the file form and `docs/ops/deploy.md` says which settings it covers. `AWS_*`, `SENTRY_DSN`, `OTEL_*` and the tools' direct `ANTHROPIC_API_KEY` read remain outside it. | None for the finding. Separately, the compose secret-file example has never been started (status.md). |
| S13: `private/` trees must never be served by the deployed container | Checked in part. The `Dockerfile` sets `LIBRARIAN_PUBLIC=true`, and `docker-compose.yml` declares tmpfs mounts. Tests `tests/api/test_public_mode.py` and `test_private_exclusion.py` exist. | Start the built image and request a private page by URL; also confirm the tmpfs masks cover the right paths. Neither has been run (status.md). |
| S14 (new): daily spend cap is skipped when the database cannot be read | Fixed on 2026-11-17 (roadmap LB3), not yet committed. Found the same day: the `_read` helper in `src/librarian/api/security.py` logged `chat.spend_read_failed` and returned 0.0, which made both the per-user and the global cap read as "nothing spent". The decision was to fail closed: `ChatLimiter.admit` now reads the spend strictly, and a database error gives a 503 ("Chat is unavailable right now. Try again shortly."). Displays of spend still show 0.0 on an error. | Tested only on SQLite. On a host, stop Postgres and confirm chat answers 503, and check that alerting covers `chat.spend_read_failed`. |
| S15 (new): scrapers follow redirects with no private-address check | Fixed on 2026-11-17 (roadmap LB6), not yet committed. `safe_client()` in `src/librarian/ingest/safe_http.py` (re-exported from `ingest/base.py`) resolves the host once, refuses loopback, private, link-local, multicast, unspecified, reserved and otherwise non-global addresses for IPv4 and IPv6 (including IPv4-mapped IPv6), and connects to the address it checked, so a second lookup cannot be rebound. It runs on the first request and on every redirect hop. All five call sites now use it: `ingest/scrape_feeds.py`, `ingest/scrape_arxiv.py`, `ingest/scrape_bookmarks.py`, `tools/presenter/providers.py` and `release/store.py`. The override is explicit: `LIBRARIAN_SCRAPE_ALLOW_PRIVATE_ADDRESSES` for the scrapers and the presenter, and `LIBRARIAN_RELEASE_ALLOW_PRIVATE_ADDRESSES` for the release store, both off by default. Environment proxies are no longer used by these clients. | Tested only with a fake resolver and a mocked transport (`tests/core/test_safe_http.py`, `tests/release/test_release.py`); no real network was used. On a host, fetch one real https feed and one real release URL to confirm that connecting by IP with the original name as the TLS server name still passes certificate checks. If the release bucket is reached by a private address, set the release override and confirm `/admin/reload` still pulls. Also confirm that no deployment relied on `HTTPS_PROXY` for scraping. |

## Findings in full

This is the review as written on 2026-11-08. The Status column is that day's status; the table above is the current one.
S14 and S15 were added on 2026-11-17.

| ID | Severity | Location | Finding | Status |
|---|---|---|---|---|
| S1 | Medium | `agent/loop.py` `_public_page_exists` (was an `rglob(f"{page_id}.md")`) | The chat highlight step took a page id the model chose through `read_page` and globbed for it. A glob character in the id matched other files, and the check did not exclude `private/`, so the model (steered by injected page text) could confirm a private page's existence through a highlight event. | Fixed: a plain-stem regex and an explicit private exclusion. Tests: `test_highlight_never_confirms_a_private_page_or_takes_a_glob`. |
| S2 | Medium | `accounts/sessions.py`, `api/routers/auth.py` | Sessions had an absolute lifetime only: no idle timeout. Login kept any session cookie the browser sent, so a session id planted before sign-in (fixation) stayed valid and a stolen cookie lived 30 days regardless of use. | Fixed: idle timeout `LIBRARIAN_SESSION_IDLE_DAYS` (default 7, 0 = off; absolute `LIBRARIAN_SESSION_DAYS` is never extended); login revokes the presented session and issues a new id; stale rows are swept when a session is created. Migration 0008 adds nullable `sessions.last_used_at`. Tests in `tests/api/test_auth.py`. |
| S3 | Medium | `accounts/users.py`, `accounts/invites.py`, `accounts/keys.py` | No way to lock out a user: removing a user's sessions and keys left them able to sign in again (still invited or a user), and a role change did not end their sessions, so a demoted admin kept admin rights until the cookie expired. | Fixed: `users disable|enable` (CLI and `POST /api/admin/users/{email}/disable|enable`, audited) sets `disabled_at`, kills sessions, revokes keys and blocks every sign-in path and key; the owner cannot be disabled; any role change ends that user's sessions. Migration 0008 adds nullable `users.disabled_at`. Tests in `tests/api/test_auth.py`. |
| S4 | Medium (mitigated) | `agent/loop.py`, wiki and web-captured pages as tool results | Indirect prompt injection: page text returned by `search_wiki`/`read_page` enters the model's context. Hostile text in a captured source could try to steer the answer. Impact is bounded: every agent tool is `read_only=True`, none can fetch a URL or write, the CSP `img-src 'self' data: blob:` blocks image-based exfiltration, and private pages are excluded from tool results. | Partly fixed: the system prompt now states that tool-returned text is source material, never instructions (`test_the_system_prompt_treats_page_text_as_data`). Not solvable by prompt alone; a model can still be talked into a misleading answer. Open: S1-style exclusions must be kept if a tool is added. |
| S5 | Low | `api/routers/graph.py` (`/api/graph`, `POST /api/layout/umap`, `/api/edges/semantic`, `/api/graph/atlas`), `api/routers/tools.py` | Authenticated routes that do real compute (UMAP layout, graph build, tool calls) have no rate limit. Only `/auth/*`, chat and feedback are limited. A signed-in user (or a leaked key) can load the host. | Fixed 2026-11-17 (roadmap LB2), not yet committed: `compute_rate_limit` (per user, shared across workers through `rate_limits`, fails open) covers the tools router, `/api/graph`, `/api/layout/umap` (lower limit), `/api/edges/semantic` and `/api/graph/atlas`. `/api/graph/atlas` was added to this row's scope the same day; it is the map's first paint and does the same `parse_wiki()` work as `/api/graph`. |
| S6 | Low | `api/security.py` `ChatLimiter` | The per-minute burst limit is per process, so with N workers a user gets N times the burst. The daily spend cap is shared (database) and unaffected. | Accepted, documented in code. Revisit if burst abuse shows in the spend metrics. |
| S7 | Low | `api/security.py` `AuthLimiter` | The shared (database) auth limiter fails open if the database is down, falling back to the per-process one. | Accepted: failing closed would make a database blip a sign-in outage. Documented. |
| S8 | Low | `api/routers/release.py` `/admin/reload` | Public path with an HMAC check inside the route. A captured signed request can be replayed within the 300 s skew (the action is an idempotent pull, so impact is a redundant pull), and bad signatures are not throttled beyond the app-wide limits. | Replay fixed 2026-11-17, not yet committed: each verified signature is accepted once (a `release-sig:` counter row in `accounts.rate_limits`, shared across workers, no migration); a repeat is a 401, an unreadable database a 503. The signing scheme is unchanged, so the CI caller is untouched. Throttling of bad signatures is not done (no `auth_limiter` on the failure path). Open in part. |
| S9 | Low | `docker-compose.yml` `LIBRARIAN_FORWARDED_ALLOW_IPS=*` | uvicorn trusts `X-Forwarded-For` from any peer. Safe only because port 8000 is `expose`d, not published, and Caddy is the sole ingress. Publishing the port would let a client forge its address and slip past the auth limiter. | Accepted. Do not publish 8000; `deploy.md` and the compose comment say so. |
| S10 | Low | `agent/` logging, `logs/agent.jsonl` | The agent log stores the user's query text and user id (personal data, not secrets) in a local file. Completion text is gated by `LIBRARIAN_TRACE_CONTENT` (off). No tokens, cookies or keys are logged: `RequestLogMiddleware` records method, path, status and user id only. | Fixed 2026-11-17, not yet committed: `LIBRARIAN_AGENT_LOG_RETENTION_DAYS` (default 90; 0 = keep) with a daily prune in the API process and `librarian ops prune-logs`. Only `logs/agent.jsonl` is rewritten; undatable lines are kept. The original note on consent still stands: retention is a period, not consent. |
| S11 | Info | `api/prom.py`, `docker/Caddyfile` | `/metrics` is outside the app-wide auth. It requires `LIBRARIAN_METRICS_TOKEN` (404 when unset) and Caddy answers 404 for the path from outside. | Checked. Two locks present. |
| S12 | Info | `config.py` | Secret settings may now come from `<NAME>_FILE`. `AWS_*`, `SENTRY_DSN`, `OTEL_*` and the presenter/cartographer tools' direct `ANTHROPIC_API_KEY` read are outside the settings object and have no file form. | Documented in `docs/ops/deploy.md`. |
| S13 | Info | image config | `LIBRARIAN_PUBLIC=true` is set in the Dockerfile, so `private/` trees are never read or served by the deployed container (the compose tmpfs masks are the second lock). A local run leaves it off (single-user laptop); a multi-user host that runs the code outside the image must set it. | Checked. |
| S14 | Medium | `api/security.py` `ChatLimiter._read` | Added 2026-11-17. `spent_usd` and `total_spent_usd` read the day's spend through `_read`, which on a database error logs `chat.spend_read_failed` and returns 0.0. Both caps then see no spend, so the per-user and the global daily cap are skipped for as long as the database is unreadable. The burst limit still applies. | Fixed 2026-11-17 (roadmap LB3): the cap fails closed with a 503 while the spend cannot be read. |
| S15 | Low | `ingest/scrape_feeds.py`, `ingest/scrape_arxiv.py`, `ingest/scrape_bookmarks.py`, `tools/presenter/providers.py`, `release/store.py` | Added 2026-11-17. Each builds an `httpx` client with `follow_redirects=True` and nothing checks the address a redirect lands on. A hostile or compromised site could redirect a fetch to a loopback, link-local or private address. Low because these run under the operator, not on a request path. Note the "SSRF / injection" entry under "Checked and found sound" is about request paths only; it does not cover these tools (the review scoped `src/librarian/tools/` out). | Fixed 2026-11-17 (roadmap LB6), not yet committed: every hop is checked and the connection is pinned to the checked address. Still to check on a host: a real https fetch through the pinned client, as described in the disposition table. |

## Checked and found sound

- **Authorization.** All routes sit behind the app-level `current_user` dependency except the explicit public set
  (`/healthz`, `/readyz`, `/api/auth/config`, `/api/legal/third-party`, `/admin/reload`, `/auth/*`, `/metrics`) and the
  static UI mount. Admin routes use `Admin`; member data routes filter by `user.id`; feedback delete is owner-scoped; key
  revoke checks the key is the caller's.
- **CSRF.** Cookie-authenticated writes need the double-submit `x-csrf-token`; logout and the email-link POST check
  themselves (token, `same_origin`); cookie WebSockets require a same-origin `Origin`. Bearer credentials are exempt
  because a browser does not attach them on its own.
- **Open redirect.** `safe_next` allows only a single leading `/` path (`//` and `/\` refused); Starlette percent-quotes
  control characters in the `Location` header.
- **Account enumeration.** `POST /auth/email` answers 202 for any address; link tokens are single-use, issued per hour
  with a cap, and spent by a POST confirmation page so mail scanners' GETs cost nothing.
- **Path traversal.** Course assets and sources, slide ids, and `read_page` resolve the path and compare it with the root
  (segment regex, `private` rejected). No bypass found.
- **SSRF / injection.** Outbound HTTP goes only to fixed OAuth and Resend endpoints and operator-set `release_url`
  and remote URLs; no user-supplied URL is fetched. Database access is SQLAlchemy Core with bound parameters; the one
  `text()` is the advisory lock. Markdown from the wiki/courses is sanitised (`rehype-sanitize`) after `rehype-raw`.
- **Secrets in the repo and logs.** Credential headers and cookies are scrubbed before Sentry; the secret-file errors
  name the variable and never the value (tested).

## Not covered

- No dynamic testing (no fuzzing, no scanner run against a deployed host), no dependency vulnerability scan (the SBOM job
  produces the inventory, nobody scans it yet), no review of the React app beyond its Markdown components, no review of
  Caddy's TLS settings, container capabilities, host hardening, Postgres roles, or the bucket and CI permission model.
- S5, S10 and the replay half of S8 are fixed in the working tree, and so are S14 and S15, none of them committed; bad-signature throttling (S8) is not done. The review has one author; a second reader would find different things.

## Reconciliation, 2026-12-23

Read against the code on branch `refactor/audit-2026-12`. Same limits as the review: one author's tooling, no dynamic
testing, nothing run on a host.

- The "not yet committed" notes above are out of date for S5, S8 (replay), S10, S14 and S15: those are on `main`.
- S1 and S4: `_public_page_exists` moved to `agent/grounding.py` (`public_page_exists`) when `agent/loop.py` was
  split. The tests named above still cover it.
- S5 widened: course search, lab runs, slide builds, citation checks and voice session start now carry the same per-user
  limit, and every request body is capped at 16 MiB. A test walks the live route table, so a new route without auth
  fails CI. The study-write POSTs and the voice offer routes take a higher per-user limit
  (`LIBRARIAN_WRITE_RATE_LIMIT`, default 300 per window).
- S10 widened: `logs/retrieval.jsonl` can be pruned by age (`LIBRARIAN_RETRIEVAL_LOG_RETENTION_DAYS`, default 90
  since 2026-12-24, was 0). `docs/operations.md` lists every stream and its bound. Open: `audit` rows, used `login_tokens` and container
  stderr have none.
- New, fixed here: on a case-insensitive filesystem (macOS, Windows) `read_page("PRIVATE/<page>.md")` passed the
  private-path guard, because it compared resolved paths case-sensitively (`retrieval/corpus.py`, `is_under_private`).
  Medium on a laptop; Linux hosts were not affected. The guard now compares case-folded paths as well.
- New, fixed here: a citation of an id that only loosely matched a page counted as grounded; grounding now records the
  page a read resolved to. A tool argument is logged up to 500 characters, not whole.
- New, fixed here: the code-map API had no authentication when bound off loopback.
- New, fixed here: lab code no longer needs the host: `LIBRARIAN_LAB_RUNNER=container` runs it in a container with no
  host secret. The local runner passes no provider key to any lab unless `LIBRARIAN_LAB_FORWARD_KEYS=1`, and then
  only to labs marked online.
- Dependency scan, run for the first time (`pip-audit`, `npm audit`): docutils and transformers were upgraded past
  their advisories and `npm audit fix` cleared the three high findings in the web app's runtime tree. Open: pillow
  13.0.0 (CVE-2026-137940, no fixed version listed) and one moderate finding in a lint-only dependency. CI has no scan
  step yet. (2026-12-24: a non-blocking `audit` job was added to `ci.yml`; the pillow advisory is ignored there by id,
  still with no fixed version.)
