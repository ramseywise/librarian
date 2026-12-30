# Librarian

A knowledge base on AI and agent engineering that your coding agent can search, and a course app for practising the same
material.

- **Wiki:** about 2,000 short, linked pages on agents, RAG, evaluation, memory, MCP, prompting, data science, data
  engineering and programming, in [`data/wiki/`](data/wiki/_index.md).
- **Courses:** about 1,000 lessons with flashcards, quizzes and runnable exercises, in `data/courses/`.
- **MCP server:** lets Claude Code, or any other MCP client, search and read the wiki while it works.
- **The pipeline that built it:** Claude compiles raw sources into the wiki, following the
  [LLM Wiki pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f).

Claude writes the pages from papers, docs, books and working notes, and each page lists its sources. Contradictions are
flagged in [`_conflicts.md`](data/wiki/_conflicts.md) for a person to settle. Check a page's sources before relying on it.

## Use it from your agent

You need Python 3.12 and [uv](https://docs.astral.sh/uv/). No API key or account is needed.

```bash
git clone https://github.com/ramseywise/librarian.git
cd librarian
uv sync                  # text search
uv sync --extra api      # optional: adds semantic search and the web app (a much larger install)
```

**Inside this repo:** open it in Claude Code and approve the `librarian` server. It is configured in `.mcp.json`.

**From another repo:** add this to that repo's `.mcp.json`. `LIBRARIAN_CALLER` is optional: it is recorded as `caller` on
each line of `logs/retrieval.jsonl`, so you can see which repo asked what.

```json
{
  "mcpServers": {
    "librarian": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/librarian", "librarian", "mcp"],
      "env": {"LIBRARIAN_CALLER": "my-repo"}
    }
  }
}
```

The first search builds the index, and later starts reuse it. Measured on 2026-12-26 on a MacBook (Apple M4 Pro, 24 GB,
macOS 26.6) with empty uv and Hugging Face caches (connection speed not measured), from a clean clone: `uv sync` took
about 2 minutes, `uv sync --extra api` about 5 minutes, and the first text-only search through the MCP server took about
37 seconds from process start to the answer. With `--extra api` the first search took about 2.5 minutes, including the
one-time 175 MB model download and the index build; calls made before that finishes answer that the index is still
building, so repeat the search after a minute or two.

A second run on 2026-12-30 (same machine model, empty caches, about 17 Mbps down, an agent driving the MCP server with a
script) took 1 m 18 s for `uv sync`, 19 s for the first text-only search and 1 m 23 s for `uv sync --extra api`. In that
run the index had been built text-only before the extra was installed and was not rebuilt on its own: every search came
back headed `DEGRADED RETRIEVAL` until `uv run librarian mcp --rebuild` was run once (1 m 05 s). Since then the server
adds the missing embeddings itself the next time it starts (covered by a test, not yet repeated on a fresh clone);
searches stay text-only for the minute or so that takes.

To run one search without an agent: `uv run librarian wiki search "how to evaluate a RAG pipeline"`.

Then ask your agent something like "search the librarian wiki for how to evaluate a RAG pipeline".

| Tool | What it does |
|---|---|
| `search_wiki(query, domain, limit, expand)` | Search by text and, if installed, by meaning. `domain` narrows to a directory or tag; `expand=True` adds pages one typed link away from the hits |
| `read_page(path_or_title)` | Read one page |
| `list_domain(domain)` | Pages in one domain, most linked first |
| `list_pages(tag, directory)` | Pages by tag or directory |
| `get_domain_briefing(domain)` | Everything in one domain: decisions first, then patterns and concepts |

The local server has nine more tools. Two read your own study history (`learning_next`, `concept_status`). Seven answer
questions about code you have indexed, and need `make codemap-api` running.

### Without cloning

If someone hosts Librarian, connect to its `/mcp` address. There is no public host yet.

```bash
claude mcp add --transport http librarian https://librarian.example.com/mcp --header "Authorization: Bearer lk_..."
```

The host's owner creates keys with `librarian keys create <email>`, or opens the address to everyone; see
[Hosted MCP](docs/operations.md#hosted-mcp). For a client that only speaks stdio, a clone can act as the bridge:

```bash
LIBRARIAN_API_KEY=lk_... LIBRARIAN_API_URL=https://librarian.example.com uv run librarian mcp
```

## Practise with the courses

You also need Node.js and npm.

```bash
make install-api install-ui
make api                 # backend on http://localhost:8000
make ui                  # in a second terminal: the app on http://localhost:5173
```

The app has the lessons, flashcards, quizzes, code exercises and a graph of how the wiki pages connect. The chat panel
needs `ANTHROPIC_API_KEY`: copy `.env.example` to `.env` and set it there. Without a key the API refuses to start;
to run the lessons without chat, start it with `LIBRARIAN_CHAT_ENABLED=false make api`.

`make api` can run exercise code on your machine, so keep it on localhost.

## Build your own

Fork the repo, drop sources into `data/raw/` (gitignored) and run `/ingest` in Claude Code. It writes pages, links them
and flags conflicts; `/lint` checks the result. Pages in `data/wiki/private/` are gitignored and stay on your machine.

Think of `data/raw/` as source code, Claude as the compiler and `data/wiki/` as the output.
[docs/ingest-workflow.md](docs/ingest-workflow.md) has the commands and source types, and [CLAUDE.md](CLAUDE.md) has the
rules Claude follows.

## Develop

```bash
make test                # Python tests
make lint-imports        # package layer rules
cd app && npm test       # web app tests
```

| Path | Contents |
|---|---|
| `src/librarian/` | Python package: `wiki/`, `ingest/`, `courses/`, `retrieval/`, `agent/`, `mcp/`, `api/` |
| `app/` | React web app |
| `data/wiki/`, `data/courses/` | The content |
| `.claude/` | Skills, agents and hooks for Claude Code |
| `infra/`, `docker/` | Deployment |

| Read more | |
|---|---|
| [Code layout](docs/code-layout.md) | Packages, layers, how the parts fit |
| [Operations](docs/operations.md) | CLI, environment settings, hosted MCP |
| [Deploy](docs/ops/deploy.md), [Docker and sign-in](docs/ops/docker-and-sign-in.md) | Running it on a host |
| [Wiki schema](docs/wiki-schema.md) | Domains, tags and page format |
| [Courses](docs/courses.md), [Frontend](docs/frontend.md) | How lessons and the app work |
| [Status](docs/status.md) | What has been tested, and where |
| [SANYI.md](docs/SANYI.md) | What may and may not change |

## Licence

| What | Licence |
|---|---|
| Code: everything except the two folders below | [MIT](LICENSE) |
| Content: `data/wiki/` and `data/courses/`, including the lab code in them | [CC BY 4.0](LICENSE-CONTENT): reuse it, with credit and a link |
| Material copied from other projects | Its own terms, listed in [data/courses/THIRD_PARTY.md](data/courses/THIRD_PARTY.md) |

The first two cover only work made for this repo. Some course folders came from sources with no licence. They are listed
under "Not cleared" in that file, and nothing here gives you permission to reuse them.
