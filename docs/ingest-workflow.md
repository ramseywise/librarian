# Building the wiki: the owner's workflow

How raw sources become wiki pages, and how often to run what. You need this only to grow a knowledge base of your own;
to use the one in this repo, the [README](../README.md) is enough. The rules Claude follows are in
[CLAUDE.md](../CLAUDE.md).

`data/raw/` is gitignored, so a clone starts with no sources. `/ingest` runs in Claude Code and uses your Claude account.

```
Sessions ──────────────────────────────► data/raw/sessions/    ─┐
Docs (.claude/skills/, CLAUDE.md) ─────► data/raw/claude-docs/  │
Repo scraper (ingest/scrape_repos.py) ─► data/raw/repos/        │
Google Drive ──MCP─────────────────────► data/raw/gdrive/       ├──► /ingest ──► data/wiki/
Notion ────────MCP─────────────────────► data/raw/notion/       │
Meetings, PDFs, web, books, articles ──► data/raw/*/           ─┘

                                            data/wiki/
                                              │
                          ┌───────────────────┼──────────────────┐
                          ▼                   ▼                  ▼
                    MCP server           /adk-context       graph UI
                  (search_wiki,        (agent builder     (React Flow graph
                   read_page,            briefing)         + chat agent)
                   get_domain_briefing)
                          │
                          ▼
               Claude Code · custom agents · any MCP client
```

## Commands

| Command | What it does |
|---|---|
| `/ingest` | Full pipeline: Notion and Google Drive through their connectors, sessions, docs and repos, then compile every changed file |
| `/ingest <path or URL>` | Compile one `data/raw/` folder or file, or fetch one page and compile it |
| `/ingest resolve` | Walk through the flagged conflicts in `data/wiki/_conflicts.md` |
| `/seed-kb --ingest` | Scrape this machine's sessions, docs and bookmarks, then ingest |
| `/query <question>` | Grounded answer from the wiki, optionally filed as a page |
| `/lint` | Health check: orphans, dead links, stale pages, open conflicts |
| `/adk-context [domain]` | Briefing before a build session |

The full list is in [.claude/skills/README.md](../.claude/skills/README.md).

To start from what you already have, run `make scrape`, then `/ingest data/raw/claude-docs/` and
`/ingest data/raw/sessions/` (sessions compile in batches of 20). The Notion and Google Drive steps need those connectors
in your own Claude Code settings; the repo does not configure them.

## When to run what

- **As sources arrive:** drop the file in and ingest it, for example
  `/ingest data/raw/meetings/2026-07-05-architecture-review.md`.
- **Weekly:** `/ingest` for a full sync, then `/lint`. To include repos you are working on, list them in
  `data/raw/repos/repos.txt` and run `uv run librarian scrape repos`, then `/ingest data/raw/repos/`.
- **Before building an agent:** `/adk-context`, or `get_domain_briefing("langgraph")` over MCP from the agent itself.
- **When a conflict is flagged:** `/ingest resolve` shows both claims and records which one is right; then `/lint`.

## Raw source types

| Directory | Source | Scraper |
|---|---|---|
| `data/raw/sessions/` | Claude Code + Codex session JSONL | `src/librarian/ingest/scrape_sessions.py` |
| `data/raw/claude-docs/` | `.claude/` docs from workspace projects | `src/librarian/ingest/scrape_claude_docs.py` |
| `data/raw/repos/` | CLAUDE.md, skills, docs from configured repos | `src/librarian/ingest/scrape_repos.py` + `repos.txt` |
| `data/raw/notion/` | Notion pages | MCP connector |
| `data/raw/gdrive/` | Google Drive docs | MCP connector |
| `data/raw/linear/` | Linear issues + projects | `src/librarian/ingest/ingest_linear.py` |
| `data/raw/pdfs/` | PDF text extracts | `src/librarian/ingest/ingest_pdf.py` |
| `data/raw/meetings/` | Meeting transcripts | Manual drop |
| `data/raw/web/` | Web article captures | Manual drop or URL mode |
| `data/raw/youtube/` | Video transcripts from subscribed channels (auto-captions are `confidence: low`; clean before compiling) | `src/librarian/ingest/scrape_youtube.py` + `youtube_channels.txt` |
| `data/raw/books/` | Book quotes + notes | Manual drop ([format](raw-formats.md)) |
| `data/raw/articles/` | Article highlights + notes | Manual drop or URL mode ([format](raw-formats.md)) |

## Wiki invariants

1. **One page per concept:** find the existing page or create one; never scatter knowledge.
2. **Conflicts are flagged, not overwritten:** contradictions go to `data/wiki/_conflicts.md` for human review.
3. **Every page has at least one backlink:** orphan pages are a lint error.
4. **`updated:` is set on every write:** pages older than 60 days are surfaced by `/lint`.
5. **Sources are cited:** every page lists the `data/raw/` files it was compiled from.
6. **Private stays private:** company-specific pages go to `data/wiki/private/` (gitignored).

Architecture changes are checked against a separate contract, [SANYI.md](SANYI.md).
