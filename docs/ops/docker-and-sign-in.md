# Docker and sign-in

What the compose stack runs, how it stores state, and who can get in. For a first deployment to a host follow
[deploy.md](deploy.md); the settings are listed in `.env.example`.

## One image

```bash
docker compose up --build   # API + built UI behind Caddy; reads .env if present
```

`data/` is mounted read-only (the private wiki and course trees are masked with empty tmpfs mounts);
indexes, caches, logs and flashcard results go to the `librarian-var` volume (`LIBRARIAN_STATE_DIR`).
Set `LIBRARIAN_API_TOKEN` in `.env`: every `/api` route and `/ws` then need `Authorization: Bearer <token>`,
and the web UI asks for the token once and keeps it in localStorage. `/healthz` and `/readyz` stay open.
Chat has a per-process burst limit (`LIBRARIAN_CHAT_RATE_LIMIT`) and a daily spend cap
(`LIBRARIAN_CHAT_DAILY_BUDGET_USD`) kept in the database, so it holds across workers and restarts; see `.env.example`.

User state (study attempts, chat spend) lives in Postgres: compose runs a `postgres` service on a
named volume (`librarian-pgdata`), not published on the host, with the password from `POSTGRES_PASSWORD`
(set it in `.env`; the default is for a laptop). The container runs `librarian db upgrade` at start.
To use a managed Postgres instead, drop the `postgres` service and its `depends_on`, and set
`DATABASE_URL=postgresql://user:password@host:5432/dbname` on the `librarian` service; the same
upgrade runs against it. With `DATABASE_URL` unset (`make api`, tests) state goes to
`var/librarian.sqlite3`. Bring an old `var/attempts.sqlite3` across once with `uv run librarian db import-attempts`,
and an old drill log with `uv run librarian db import-drill-log` (both idempotent, both take
`--user EMAIL`, default the owner; the source files are left alone).

## Run with Docker

```bash
echo 'LIBRARIAN_API_TOKEN=<a long random string>' >> .env
make app            # local, single user: API only, http://localhost:8000 (loopback, no TLS)
make app-build      # same, rebuilding the image

mkdir -p data/wiki/private data/courses/private
LIBRARIAN_DOMAIN=librarian.example.com docker compose up -d --build   # Caddy + TLS on 80/443
```

- `make app` adds `docker-compose.local.yml`, which publishes the API on `127.0.0.1:${LIBRARIAN_PORT:-8000}`.
  Plain `docker compose up` publishes no API port: only the `caddy` service (pinned `caddy:2.10.2-alpine`,
  `docker/Caddyfile`) is reachable, on 80 and 443, and proxies to `librarian:8000`.
- `LIBRARIAN_DOMAIN` is the public host name. A real domain gets a Let's Encrypt certificate (80 and 443 must
  reach the host) and an HSTS header. Unset or `localhost` uses Caddy's internal CA: `https://localhost` works with a
  one-time browser warning, and no HSTS is sent. Certificates live in the `caddy-data` volume.
- The API sets the CSP (`script-src` hashes the inline theme script in `index.html`), `frame-ancestors 'none'`,
  `Referrer-Policy`, `Permissions-Policy` and `nosniff` itself (`api/security.py`), so a route's own CSP (course assets) is kept.
  `/ws` and the `/api/chat/stream` SSE pass through Caddy (SSE unbuffered, uncompressed).
- `make deploy-content DEPLOY_HOST=user@host DEPLOY_PATH=/srv/librarian` rsyncs `data/wiki` and `data/courses` to
  `$DEPLOY_PATH/data/` (`scripts/deploy-content.sh`). It refuses to run without `DEPLOY_HOST` and `DEPLOY_PATH`,
  excludes `private/`, aborts if the dry run lists any `private/` path, fails if any file under a `private/` directory
  exists at the destination afterwards, then runs `docker compose restart librarian` over ssh.

- Sign-in is required: `LIBRARIAN_API_TOKEN`, a login method, or both. The container binds `0.0.0.0`, and
  `librarian api` refuses to bind a non-loopback host with neither unless you pass `--insecure` (serves unauthenticated).

## Sign-in

Google, GitHub and email links (Resend) are each on when their settings are set (`.env.example`, "Sign-in").
Any of them also needs `LIBRARIAN_PUBLIC_URL` (compose derives `https://$LIBRARIAN_DOMAIN`) and a 32+ character
`LIBRARIAN_SESSION_SECRET`; `librarian api --check` says what is missing. Register the OAuth callbacks as
`<PUBLIC_URL>/auth/callback/google` and `<PUBLIC_URL>/auth/callback/github`.

- Only the owner (`LIBRARIAN_OWNER_EMAIL`), existing users and invited emails get in: `librarian users invite <email>`
  (or `POST /api/admin/invites`), `librarian users invites`, and `librarian users promote <email> [--member]` for the admin role.
  The provider must say the email is verified; for GitHub the verified primary email is used.
- A session is an HttpOnly `lb_session` cookie (SameSite=Lax, Secure on https, `LIBRARIAN_SESSION_DAYS`). A cookie-authenticated
  write also needs the `lb_csrf` cookie's value in an `X-CSRF-Token` header, and a cookie `/ws` needs a same-origin `Origin`.
  A bearer key or token needs neither.
- An email link works once, for 15 minutes, and opens a confirm page first, so a mail scanner fetching it spends nothing.
  `/auth/*` is rate limited per client address; behind Caddy compose trusts its `X-Forwarded-For` (`LIBRARIAN_FORWARDED_ALLOW_IPS`).
- Sign-ins, refusals, keys, invites, role changes and `/admin/reload` go to the `audit` table: `GET /api/admin/audit`.
- Keep `LIBRARIAN_API_TOKEN` until sign-in has been checked end to end on the deployment; it still acts as the owner.
- The image sets `LIBRARIAN_PUBLIC=true`, so `private/` wiki and course trees are never read,
  indexed or served, whatever is on disk (the compose tmpfs masks are a second lock).
