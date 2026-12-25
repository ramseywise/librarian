# Code layout and agent layer

Moved from CLAUDE.md. The code-layout contract: the three import layers are enforced by `make lint-imports`.

## Overview

**Visualization:** Obsidian native graph view (wikilinks = edges). Install the Graph
Analysis community plugin for cosine-similarity edges between pages. Do NOT use the
Streamlit visualizer — it was deprecated and the script has since been removed.

**Agent layer:** `src/librarian/agent/` — `tools.py` is the one registry of read-only tools (typed
params, schema, implementation) that both the chat agent and the MCP server build from, and `loop.py`
is the Anthropic-based chat agent (#96) tool loop, streamed via SSE (`POST /api/chat/stream`) to the React graph UI's chat panel. No
write-back route or tool exists; the UI is read-only over the wiki. The same registry is served to MCP clients twice: over
stdio (`src/librarian/mcp/server.py`, `librarian mcp`) and over HTTP at `/mcp` (`src/librarian/api/hosted_mcp.py`), both through
`src/librarian/agent/mcp_adapter.py`. `loop.py` holds the orchestration only; its parts sit beside it: `prompt.py` (system
prompt, frames, tool specs), `history.py` (bounds), `tool_execution.py` (one call: permission, execution, failure),
`grounding.py` (citations and the evidence behind them), `events.py` (the stream's shapes), `telemetry.py` (the answer log,
token accounting) and `providers.py` (which client). A call returns a typed `ToolResult` (`tools.py`: status, content,
error code, retryable); `Tool.run` is its text, which the MCP surfaces return. The chat loop refuses a tool that is not
read-only (`tool_execution.permitted`).

**Frontend modules split out of the large components:** `app/src/components/graph/` (WikiGraph's selectors, layout steps
and hooks), `app/src/components/atlas/` (`atlasView.ts`, `atlasCursor.ts`, `atlasMorph.ts`, `AtlasLabels.tsx`, `hooks/`)
and `app/src/hooks/chat/` (`sseTransport.ts`, `chatReducer.ts` with the stream's state machine, `types.ts`).

**Feature notes:** the map filter panel, the atlas and glossary, the skill verbs, the retrieval eval
gate and the code index (`src/librarian/tools/codemap/`, MCP `find_symbol`/`repo_map`) are described in the wiki page
[Librarian Repo Feature Notes](feature-notes.md). Rules that survive from them:

- The graph UI's map panel is an overlay: `data/wiki/` directories stay the canonical domains for tags, MCP and `/lint`. Private pages never appear in it. The domain grouping (`src/librarian/wiki/areas.py`, directories at the courses' grain as areas, one per course) is part of that overlay: a directory in no area shows as its own sector and `wiki sync-check` notes it.
- Every wiki verb/skill (`/quiz`, `/gaps`, `/challenge`, `/wiki-weekly`, `/harness-audit`, `/evals-bootstrap`, `/wiki-graph`, `/write`) skips private pages. `/wiki-weekly` is the wiki's report; `/weekly` is the course's. `/wiki-rename` (`librarian.wiki.rename`) rewrites links in `private/` too, reporting those only as a count.
- A ranking change must clear all six `make eval-gate` arms (`sem`, `nofts`, `uniform`, `course`, `graph`, `multihop`). Backlinks are deliberately not a ranking signal; never judge ranking on `sem` alone.

**Skills and unattended jobs:** skills live flat in `.claude/skills/<name>/SKILL.md` and are grouped by product in
`.claude/skills/README.md` (wiki, course, build). A skill keeps the judgement and the order; mechanical steps are
`librarian` verbs. Scheduled work runs headless with `librarian jobs run <name>` (Agent SDK, restricted tools, never
commits). See `.claude/skills/README.md`.

## Code Layout

- `src/librarian/` — the library, installed as the `librarian` package: `config.py` (every path and
  setting; `LIBRARIAN_ROOT` or a `pyproject.toml` above the package locates the repo), `log_config.py`,
  `cli.py`, `accounts/` (users, API keys; the API's `current_user` resolves them),
  `wiki/` (parser, health, telemetry, graph, rename, relinker, common), `retrieval/`
  (index, search/read API, embeddings; ranking is `ranking.py` for the order of steps over `candidates.py`, `blend.py`, `section_signal.py`, `cross_encoder.py` (the default second stage) and `expansion.py`, with `query_cache.py` in front of it for repeated queries), `courses/` (catalog, curriculum, leitner, glossary) and `ingest/`
  (scrapers, ingest gate, manifest, raw lint).
- Also inside the `librarian` package, in three layers (enforced by import-linter, `make lint-imports`):
  entry points `api/` (FastAPI, `librarian api`; routers in `api/routers/`, logic in the core) and `mcp/`
  (FastMCP, `librarian mcp`), plus `voice/` (below), independent of each other and using only the public names of
  `librarian.retrieval`; `agent/` (the tool registry and chat loop they share); `tools/` (`slides`, `presenter`, `codemap`, `cartographer`: what builds the media and content; they must not import api/mcp; `mcp`
  imports codemap's tools); and the core below (`courses`, `retrieval`, `wiki`, `ingest`, `accounts`, `db`), which imports none of them.
- `voice/` — conversational voice (flashcard, explain-your-approach, interview practice), an optional
  third entry point that runs in its **own process** on `127.0.0.1:8200` (`make voice`, or `librarian voice`) with
  its own env (`.venv-voice`, the `voice` extra: pipecat, Whisper, Kokoro). `api/routers/voice.py` is only a thin
  broker: it forwards over httpx with the signed-in user in `x-librarian-user` and answers 503 when the voice
  server is down; it imports neither `librarian.voice` nor pipecat. Pure-logic modules (`policy`, `conversation`,
  `drill_prompt`, `tools`, `grades`) import without pipecat; only `pipeline.py` needs it. Grades are written per
  user through `librarian.courses.learning.record_event` (kind `voice_grade`); drill prompts come from public
  `data/courses/` only, and interviewing is always local speech. The core must not import `librarian.voice`.
  In the browser, the chat mic is default-deny per page (`pageAllowsDictation` in `app/src/voice/policy.ts`): it
  is off beside study, practice and concept pages, which mix items from every course including interviewing, and
  off on any page whose course is local-only. It is on for the graph, intake and other pages with no course
  content. `app/src/voice/__tests__/policy.test.ts` pins every page variant, and `tests/voice/test_voice_policy.py`
  checks that the local-only course list matches the server's.
- `app/` — the React/Vite frontend only (`app/src/`, built to `app/dist/`, served by the API). The single
  `Dockerfile` at the repo root builds it and the API into one image.
- Cartographer (`src/librarian/tools/cartographer/`: the session parser, the `data/sessions.db` session table and its daily sync, weekly sweep) runs as `uv run cartographer`. What is derived from the store (findings, verdicts, git and PR facts, the dashboard) lives in guacamayo. The `skill_runs` column holds each session's skill runs as JSON `{skill: {"user": n, "model": n}}` (who started the run); it is complete from 2026-11-25 (`SKILL_RUNS_SINCE` in `factstore.py`) and NULL, meaning unknown, on older rows whose transcript had rotated out.

## Not verified

- The Obsidian "Graph Analysis" plugin giving cosine-similarity edges between pages. This describes a third-party
  plugin and has not been checked.
