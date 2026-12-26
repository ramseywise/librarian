"""The chat agent's tool-use loop: `run_agent_stream` and the client it runs on.

The loop is the orchestration only. What it is made of lives beside it: `prompt` (system prompt
and frames), `history` (bounds), `tool_execution` (one call, permission and failure), `grounding`
(citations and the evidence behind them), `events` (the stream's shapes), `telemetry` (the answer
log and token accounting) and `providers` (which client). The names other modules and the tests
import from here are kept below.
"""

from __future__ import annotations

import asyncio
import json
import time
import uuid
from collections.abc import AsyncGenerator, Callable, Sequence
from dataclasses import asdict, replace
from typing import Any, cast

import anthropic

from librarian.agent import errors, events, providers, support
from librarian.agent import grounding as grounding_mod
from librarian.agent.grounding import CITATION_RE, Evidence, extract_citations
from librarian.agent.grounding import public_page_exists as _public_page_exists
from librarian.agent.history import MAX_HISTORY_CHARS, MAX_HISTORY_TURNS
from librarian.agent.history import cap as _cap
from librarian.agent.history import trim_history as _trim_history
from librarian.agent.prompt import BRIEF_FRAME as _BRIEF_FRAME
from librarian.agent.prompt import PROMPT_VERSION, system_blocks, tool_specs
from librarian.agent.prompt import STUDY_FRAME as _STUDY_FRAME
from librarian.agent.prompt import SYSTEM as _SYSTEM
from librarian.agent.telemetry import AGENT_LOG_NAME
from librarian.agent.telemetry import cost as _cost
from librarian.agent.telemetry import jsonable as _jsonable
from librarian.agent.telemetry import log_answer as _log_answer
from librarian.agent.telemetry import usage_tokens as _usage_tokens
from librarian.agent.tool_execution import run_tool as _run_tool
from librarian.agent.tools import CHAT, Tool, ToolContext, tools_for
from librarian.config import get_release, get_settings
from librarian.log_config import get_logger
from librarian.observability import (
    NoopSpan,
    end_span,
    experiment,
    start_span,
    trace_content_enabled,
)
from librarian.pricing import TokenUsage
from librarian.retrieval import ranking

__all__ = [
    "AGENT_LOG_NAME",
    "CITATION_RE",
    "MAX_HISTORY_CHARS",
    "MAX_HISTORY_TURNS",
    "MAX_TOKENS",
    "MAX_TURNS",
    "PROMPT_VERSION",
    "_BRIEF_FRAME",
    "_STUDY_FRAME",
    "_SYSTEM",
    "_cap",
    "_get_client",
    "_public_page_exists",
    "_trim_history",
    "default_model",
    "extract_citations",
    "run_agent_stream",
]

log = get_logger(__name__)


def default_model() -> str:
    """The model used when a caller does not pass one (`Settings.chat_model`)."""
    return get_settings().chat_model


# Limits on one answer: output tokens per model call, model turns, and wall-clock seconds (#33).
MAX_TOKENS = 8192
MAX_TURNS = 8
STREAM_TIMEOUT_S = 300

_client: anthropic.AsyncAnthropic | None = None


def _get_client() -> anthropic.AsyncAnthropic:
    """Lazily build the default client from the environment (`providers.build_client`).

    Only used when run_agent_stream is called without an injected client.
    """
    global _client
    if _client is None:
        _client = providers.build_client(get_settings())
    return _client


async def run_agent_stream(
    query: str,
    history: Sequence[dict[str, str]] | None = None,
    *,
    client: anthropic.AsyncAnthropic | None = None,
    model: str | None = None,
    source: str = "chat",
    on_usage: Callable[[TokenUsage], None] | None = None,
    tool_names: Sequence[str] | None = None,
    context: ToolContext | None = None,
    user_id: str | None = None,
    variant: str | None = None,
    release: str | None = None,
    brief: str | None = None,
    study: str | None = None,
) -> AsyncGenerator[dict[str, Any], None]:
    """Run the tool-use loop and yield SSE-ready events.

    Events: token* → grounding → highlight? → done (with `answer_id`). Grounding is emitted even after an
    error, over whatever was read; its `unsupported` lists cited pages that were read but whose
    claim was not found in them (`agent.support`; a judge refines it only when
    `Settings.claim_judge` is on, billed through `on_usage`); its `sources` hold each cited page's id and content hash
    (`retrieval.citations`), which the telemetry line keeps too. `history` is prior text-only user/assistant turns
    (validated at the API boundary, trimmed here). `client` is injectable so tests and
    the eval harness can drive the loop without the env.
    `source` tags the telemetry line so eval traffic can be filtered from chat.
    `on_usage(TokenUsage)` is called after each model turn, so a spend cap sees the cost of a
    stream that is later cut off. Each turn is an `agent.turn` span holding a model-call span and
    one `agent.tool` span per tool call (`librarian.observability`; no-ops unless tracing is on).
    `tool_names` picks the registry tools offered to the model (default: every chat tool).
    `context` is handed to each tool call; it is the seam for request context (the lesson a
    user has open), and nothing reads it yet.
    `user_id` (None in open mode) and `variant` (the caller's experiment string; default the
    process-wide one) go on the telemetry line with a fresh `answer_id`, which the final `done`
    event carries so a rating can name the answer. `release` is the served content release (default:
    the build's); the line also carries `usage` and, for a priced model, `cost_usd`.
    `brief` is what the user has open (a lab, their edit and its run), built by the server: it goes
    in a system block after the cached prompt, framed as material to read, not instructions.
    `study` is the card, question or lesson the user is studying, built by the server the same
    way; it puts the answer in tutor mode.
    """
    answer_id = uuid.uuid4().hex
    variant = experiment() if variant is None else variant
    settings = get_settings()
    model = model or settings.chat_model
    release = release or get_release()
    total = TokenUsage()
    tools: dict[str, Tool] = {t.name: t for t in tools_for(CHAT, tool_names)}
    specs = tool_specs(tools.values())
    system = system_blocks(settings, brief, study)
    ctx = (
        replace(context, user_id=context.user_id or user_id)
        if context
        else ToolContext(surface=CHAT, user_id=user_id)
    )
    started = time.monotonic()
    prior = _trim_history(history or [])
    messages: list[dict[str, Any]] = [*prior, {"role": "user", "content": query}]
    evidence = Evidence()
    pairs: list[support.Pair] = []
    answer_parts: list[str] = []
    turns = 0
    stop_reason: str | None = None
    error = False
    # Spans stay open across the yields below, so they are started, not made current (a context
    # attached in one resume of this generator could detach in another). `end_span` is idempotent.
    turn_span: Any = NoopSpan()  # replaced each turn; whatever is open is ended in `finally`
    model_span: Any = turn_span

    def grounding() -> dict[str, Any]:
        nonlocal pairs
        fields, pairs = grounding_mod.report(
            "".join(answer_parts), evidence, settings.claim_support_min_overlap
        )
        return fields

    answered = False  # the model loop is over (cleanly or on a handled error)
    checked: dict[str, Any] | None = None  # the grounding sent to the client, once it is
    try:
        try:
            client = client or _get_client()
            async with asyncio.timeout(STREAM_TIMEOUT_S):
                for _ in range(MAX_TURNS):
                    turns += 1
                    end_span(model_span)
                    end_span(turn_span)
                    turn_span = start_span(
                        "agent.turn",
                        turn=turns,
                        source=source,
                        **{"gen_ai.request.model": model},
                    )
                    if turns == 1 and trace_content_enabled():
                        turn_span.set_attribute("gen_ai.prompt", query)
                    model_span = start_span(
                        "gen_ai.chat",
                        parent=turn_span,
                        **{
                            "gen_ai.operation.name": "chat",
                            "gen_ai.system": settings.chat_provider,
                            "gen_ai.request.model": model,
                            "gen_ai.request.max_tokens": MAX_TOKENS,
                        },
                    )
                    if settings.agent_debug_context:
                        # Exactly what this call sends: holds the user's material, so opt-in.
                        log.info(
                            "agent.context",
                            answer_id=answer_id,
                            turn=turns,
                            model=model,
                            system=json.dumps(system),
                            messages=json.dumps(messages, default=_jsonable),
                        )
                    model_started = time.monotonic()
                    # Stream every turn: unlike Gemini, tool_use arrives as its own block
                    # type, so text deltas are never ambiguous with a pending call. Text on
                    # a tool-calling turn is preamble and is streamed as it comes.
                    async with client.messages.stream(
                        model=model,
                        max_tokens=MAX_TOKENS,
                        system=cast("Any", system),
                        # Plain dicts in the API's wire shape; the SDK's TypedDict unions are not
                        # worth mirroring here.
                        tools=cast("Any", specs),
                        messages=cast("Any", messages),
                    ) as stream:
                        async for event in stream:
                            if (
                                event.type == "content_block_delta"
                                and event.delta.type == "text_delta"
                            ):
                                answer_parts.append(event.delta.text)
                                yield events.token(event.delta.text)
                        response = await stream.get_final_message()

                    usage = _usage_tokens(response)
                    model_span.set_attributes(
                        {
                            "gen_ai.usage.input_tokens": usage.input,
                            "gen_ai.usage.output_tokens": usage.output,
                            "gen_ai.usage.cache_read.input_tokens": usage.cache_read,
                            "gen_ai.usage.cache_creation.input_tokens": usage.cache_write,
                            "latency_ms": round((time.monotonic() - model_started) * 1000),
                        }
                    )
                    if isinstance(response.stop_reason, str):
                        model_span.set_attribute(
                            "gen_ai.response.finish_reasons", [response.stop_reason]
                        )
                    if isinstance(getattr(response, "model", None), str):
                        model_span.set_attribute("gen_ai.response.model", response.model)
                    end_span(model_span)
                    total = total + usage
                    if on_usage is not None:
                        on_usage(usage)

                    stop_reason = response.stop_reason
                    if response.stop_reason == "refusal":
                        yield events.token(events.REFUSED)
                        break

                    tool_uses = [b for b in response.content if b.type == "tool_use"]
                    if not tool_uses:
                        break  # final answer turn — text already streamed above
                    if turns == MAX_TURNS:
                        # Budget spent with calls still pending: say so rather than end on
                        # a preamble that reads like a truncated answer.
                        stop_reason = "max_turns"
                        yield events.token(events.MAX_TURNS_REACHED)
                        break

                    messages.append({"role": "assistant", "content": response.content})

                    # Calls in one turn run concurrently; results and the bookkeeping below
                    # follow block order, so they stay deterministic.
                    parsed = [(b, dict(b.input or {}), tools.get(b.name)) for b in tool_uses]
                    outcomes = await asyncio.gather(
                        *(_run_tool(tool, b.name, args, ctx, turn_span) for b, args, tool in parsed)
                    )
                    tool_results: list[dict[str, Any]] = []
                    for (block, args, tool), result in zip(parsed, outcomes, strict=True):
                        evidence.record(block.name, tool, args, result)
                        tool_result: dict[str, Any] = {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": _cap(result.content, settings.agent_tool_result_max_chars),
                        }
                        if result.is_error:
                            tool_result["is_error"] = True
                        tool_results.append(tool_result)

                    messages.append({"role": "user", "content": tool_results})
        except TimeoutError:
            stop_reason = "timeout"
            error = True
            turn_span.set_attribute("is_error", True)
            log.error("agent.stream.timeout", turns=turns)
            yield events.token(events.TIMED_OUT)
        except Exception as exc:
            category = errors.classify(exc)
            # A provider failure is named for what it is; our own bug keeps the "error" reason.
            stop_reason = "error" if category == errors.INTERNAL_ERROR else category
            error = True
            turn_span.set_attribute("is_error", True)
            turn_span.set_attribute("error.category", category)
            model_span.record_exception(exc)
            log.error(
                "agent.stream.failed",
                error=str(exc),
                error_type=type(exc).__name__,
                error_category=category,
                retryable=errors.is_retryable(category),
            )
            yield events.token(events.TIMED_OUT if category == errors.TIMEOUT else events.FAILED)
        answered = True

        # Grounding is checked per answer: a citation counts only if that page was read in
        # this run. Before this, "never invent content" was a prompt line with no check.
        checked = grounding()
        failing = [p for p in pairs if not p.supported]
        if settings.claim_judge and failing and not error:
            # Behind a flag. A judge that fails or cannot be read leaves the check's result.
            try:
                async with asyncio.timeout(settings.claim_judge_timeout_s):
                    verdicts, usage = await support.judge(
                        client or _get_client(),
                        model,
                        failing,
                        evidence.page_texts,
                        page_chars=settings.claim_judge_page_chars,
                    )
                total = total + usage
                if on_usage is not None:
                    on_usage(usage)
                if verdicts is not None:
                    for pair, verdict in zip(failing, verdicts, strict=True):
                        pair.supported = verdict
                    checked.update(support.summary(pairs, judged=True))
            except Exception as exc:
                log.warning(
                    "agent.claim_judge.failed", error=str(exc), error_type=type(exc).__name__
                )
        yield events.grounding(checked)

        # Highlight stays sourced from tool results only — a cited id is never added, so a
        # hallucinated citation cannot light up a graph node.
        valid_pages = evidence.highlight()
        if valid_pages:
            yield events.highlight(valid_pages)
        yield events.done(answer_id)
    except (asyncio.CancelledError, GeneratorExit):
        # Client went away. No yield from here on; the finally below still logs.
        if not answered:
            stop_reason = "cancelled"
        log.info("agent.stream.cancelled", turns=turns, answered=answered)
        raise
    finally:
        # Runs on normal end, error and client disconnect alike, so every answer is logged once.
        turn_span.set_attribute("stop_reason", stop_reason or "")
        if trace_content_enabled():
            turn_span.set_attribute("gen_ai.completion", "".join(answer_parts))
        end_span(model_span)
        end_span(turn_span)
        # The hashes logged are the ones the client was sent, not a second reading of the pages.
        checked = checked or grounding()
        _log_answer(
            source=source,
            answer_id=answer_id,
            experiment=variant,
            user_id=user_id,
            release=release,
            model=model,
            **ranking.serving_version(),
            prompt_version=PROMPT_VERSION,
            usage=asdict(total),
            cost_usd=_cost(model, total),
            query=query,
            n_history=len(prior),
            turns=turns,
            tool_calls=evidence.tool_calls,
            pages_read=evidence.pages_read,
            cited=checked["cited"],
            ungrounded=checked["ungrounded"],
            sources=checked["sources"],
            unsupported=checked["unsupported"],
            support=checked["support"],
            latency_ms=round((time.monotonic() - started) * 1000),
            stop_reason=stop_reason,
            error=error,
        )
