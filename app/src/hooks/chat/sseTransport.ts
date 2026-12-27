import { z } from "zod";
import { apiFetch } from "../../utils/api";

/**
 * Incremental SSE parser for the `data: <json>` frames the backend emits. Handles
 * frames split across chunks, CRLF line endings, `data:` without the space, and a final
 * line without a trailing newline (call `end()` when the stream closes).
 */
export function createSseParser(onEvent: (event: Record<string, unknown>) => void) {
  let buffer = "";

  let eventType: string | undefined;

  function handleLine(raw: string) {
    const line = raw.endsWith("\r") ? raw.slice(0, -1) : raw;
    if (line.startsWith("event:")) {
      eventType = line.slice(6).trim();
      return;
    }
    if (!line.startsWith("data:")) return;
    const payload = line.slice(line.startsWith("data: ") ? 6 : 5);
    let event: unknown;
    try {
      event = JSON.parse(payload);
    } catch {
      console.warn(
        `chat stream: malformed SSE frame${eventType ? ` (event: ${eventType})` : ""}: ${payload.slice(0, 200)}`,
      );
      return;
    }
    if (event && typeof event === "object") onEvent(event as Record<string, unknown>);
  }

  return {
    push(chunk: string) {
      buffer += chunk;
      const lines = buffer.split("\n");
      buffer = lines.pop() ?? "";
      lines.forEach(handleLine);
    },
    end() {
      if (buffer) handleLine(buffer);
      buffer = "";
    },
  };
}

/** User-facing message for a non-OK HTTP response, from the FastAPI `detail` if any. */
export function describeHttpError(status: number, body: unknown): string {
  if (status >= 500) return `Server error (HTTP ${status})`;
  const detail = (body as { detail?: unknown } | null)?.detail;
  if (typeof detail === "string" && detail.trim()) return detail;
  if (Array.isArray(detail) && detail.length > 0) {
    // 422: a list of pydantic errors; show the first.
    const first = detail[0] as { msg?: unknown; loc?: unknown };
    if (typeof first?.msg === "string") {
      const loc = Array.isArray(first.loc) ? first.loc.filter((p) => p !== "body").join(".") : "";
      return loc ? `${first.msg} (${loc})` : first.msg;
    }
  }
  return `Request failed (HTTP ${status})`;
}

export const NETWORK_ERROR = "Could not reach the API";
export const EARLY_CLOSE = "The response ended early";

const tokenEventSchema = z.object({ type: z.literal("token"), content: z.string() });

/** `run_agent_stream`'s grounding event (src/librarian/agent/loop.py), sent once after the last token. */
const groundingEventSchema = z.object({
  type: z.literal("grounding"),
  cited: z.array(z.string()),
  pages_read: z.array(z.string()),
  ungrounded: z.array(z.string()),
  unsupported: z.array(z.string()).default([]),
  sources: z.array(z.object({ id: z.string(), hash: z.string() })).default([]),
});

const highlightEventSchema = z.object({ type: z.literal("highlight"), pages: z.array(z.string()) });

const doneEventSchema = z.object({ type: z.literal("done"), answer_id: z.string().nullish() });

const chatEventSchemas = {
  token: tokenEventSchema,
  grounding: groundingEventSchema,
  highlight: highlightEventSchema,
  done: doneEventSchema,
} as const;

export type TokenEvent = z.infer<typeof tokenEventSchema>;
export type GroundingEvent = z.infer<typeof groundingEventSchema>;
export type HighlightEvent = z.infer<typeof highlightEventSchema>;
export type DoneEvent = z.infer<typeof doneEventSchema>;
export type ChatStreamEvent = TokenEvent | GroundingEvent | HighlightEvent | DoneEvent;

/**
 * One parsed frame checked against the chat event contract. An unknown `type` is skipped
 * without a warning (the server may add events); a known type with the wrong shape is
 * warned about and skipped.
 */
export function validateChatEvent(raw: Record<string, unknown>): ChatStreamEvent | null {
  const type = raw.type;
  if (typeof type !== "string" || !Object.prototype.hasOwnProperty.call(chatEventSchemas, type)) return null;
  const result = chatEventSchemas[type as keyof typeof chatEventSchemas].safeParse(raw);
  if (!result.success) {
    console.warn(`chat stream: invalid ${type} event: ${result.error.issues[0]?.message ?? "bad shape"}`);
    return null;
  }
  return result.data;
}

/** How a stream ended. `completed` means a `done` event arrived; partial text is kept in every case. */
export type StreamEnd = { kind: "completed" } | { kind: "aborted" } | { kind: "failed"; note: string };

export interface ChatStreamOptions {
  body: unknown;
  signal: AbortSignal;
  /** The server accepted the request and the event stream is open. */
  onOpen: () => void;
  onEvent: (event: ChatStreamEvent) => void;
}

/**
 * POST /api/chat/stream and deliver its validated events until `done`, the stream closing,
 * an error, or `signal` aborting. Never throws. Nothing is delivered after `done`: the
 * server sends it last, and the reader is released at that point.
 */
export async function streamChat({ body, signal, onOpen, onEvent }: ChatStreamOptions): Promise<StreamEnd> {
  let resp: Response;
  try {
    resp = await apiFetch("/api/chat/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal,
    });
  } catch (err) {
    if (signal.aborted) return { kind: "aborted" };
    console.error("chat stream error:", err);
    return { kind: "failed", note: NETWORK_ERROR };
  }

  if (!resp.ok) {
    const errorBody: unknown = await resp.json().catch(() => null);
    if (signal.aborted) return { kind: "aborted" };
    return { kind: "failed", note: describeHttpError(resp.status, errorBody) };
  }
  if (!resp.body) return { kind: "failed", note: EARLY_CLOSE };

  onOpen();

  let receivedDone = false;
  const parser = createSseParser((raw) => {
    if (receivedDone) return;
    const event = validateChatEvent(raw);
    if (!event) return;
    if (event.type === "done") receivedDone = true;
    onEvent(event);
  });

  const reader = resp.body.getReader();
  const decoder = new TextDecoder();
  try {
    while (!receivedDone) {
      const { done, value } = await reader.read();
      if (done) {
        parser.push(decoder.decode());
        parser.end();
        break;
      }
      parser.push(decoder.decode(value, { stream: true }));
    }
  } catch (err) {
    if (signal.aborted) return { kind: "aborted" };
    console.error("chat stream error:", err);
    return { kind: "failed", note: EARLY_CLOSE };
  }

  if (receivedDone) {
    await reader.cancel().catch(() => {});
    return { kind: "completed" };
  }
  if (signal.aborted) return { kind: "aborted" };
  return { kind: "failed", note: EARLY_CLOSE };
}
