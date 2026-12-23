import type { ChatStreamEvent, StreamEnd } from "./sseTransport";
import type { ChatMessage, Grounding } from "./types";

export const STOPPED = "stopped";

/**
 * Lifecycle of the current reply.
 *
 * idle → connecting (send) → streaming (open) → grounding (grounding event) → completed (done).
 * `done` straight from streaming also completes. Any active state ends in cancelled (stop)
 * or failed (network, HTTP, or the stream closing before `done`). A server-side error or
 * timeout arrives as token text followed by grounding and done, so it ends in completed:
 * the client cannot tell it apart from an answer without reading the text.
 */
export type StreamStatus = "idle" | "connecting" | "streaming" | "grounding" | "completed" | "cancelled" | "failed";

export const ACTIVE_STATUSES: ReadonlySet<StreamStatus> = new Set(["connecting", "streaming", "grounding"]);

export const isActive = (status: StreamStatus) => ACTIVE_STATUSES.has(status);

export interface ChatState {
  messages: ChatMessage[];
  status: StreamStatus;
  /** The request whose reply is the last message; actions for any other request are ignored. */
  requestId: number | null;
  assistantId: string | null;
}

export type ChatAction =
  | { type: "send"; requestId: number; query: string; now: number }
  | { type: "open"; requestId: number }
  | { type: "event"; requestId: number; event: ChatStreamEvent }
  | { type: "end"; requestId: number; end: StreamEnd }
  | { type: "cancel"; requestId: number }
  | { type: "clear" };

export const initialChatState: ChatState = { messages: [], status: "idle", requestId: null, assistantId: null };

function patchAssistant(state: ChatState, status: StreamStatus, fn: (m: ChatMessage) => ChatMessage): ChatState {
  return {
    ...state,
    status,
    messages: state.messages.map((m) => (m.id === state.assistantId ? fn(m) : m)),
  };
}

function settle(state: ChatState, status: StreamStatus, fn: (m: ChatMessage) => ChatMessage = (m) => m): ChatState {
  return patchAssistant(state, status, (m) => ({ ...fn(m), streaming: false }));
}

function applyEvent(state: ChatState, event: ChatStreamEvent): ChatState {
  const { status } = state;
  switch (event.type) {
    case "token":
      if (status !== "streaming") return state;
      return patchAssistant(state, status, (m) => ({ ...m, content: m.content + event.content }));
    case "grounding": {
      if (status !== "streaming") return state;
      const grounding: Grounding = {
        cited: event.cited,
        pagesRead: event.pages_read,
        ungrounded: event.ungrounded,
        unsupported: event.unsupported,
        sources: event.sources,
      };
      return patchAssistant(state, "grounding", (m) => ({ ...m, grounding }));
    }
    case "done": {
      if (status !== "streaming" && status !== "grounding") return state;
      const answerId = event.answer_id || undefined;
      return settle(state, "completed", (m) => (answerId ? { ...m, answerId } : m));
    }
    case "highlight":
      return state;
  }
}

/**
 * The chat transcript and the current reply's status. Pure: a transition the lifecycle does
 * not allow, or an action for a request that is no longer current, returns `state` unchanged.
 */
export function chatReducer(state: ChatState, action: ChatAction): ChatState {
  if (action.type === "clear") return initialChatState;

  if (action.type === "send") {
    if (isActive(state.status)) return state;
    const { requestId, query, now } = action;
    const assistantId = `a-${now}-${requestId}`;
    return {
      status: "connecting",
      requestId,
      assistantId,
      messages: [
        ...state.messages,
        { id: `u-${now}-${requestId}`, role: "user", content: query, streaming: false },
        { id: assistantId, role: "assistant", content: "", streaming: true },
      ],
    };
  }

  if (action.requestId !== state.requestId || !isActive(state.status)) return state;

  switch (action.type) {
    case "open":
      return state.status === "connecting" ? { ...state, status: "streaming" } : state;
    case "event":
      return applyEvent(state, action.event);
    case "cancel":
      return settle(state, "cancelled", (m) => ({ ...m, error: true, stopped: true, note: STOPPED }));
    case "end": {
      const { end } = action;
      if (end.kind === "aborted") {
        return settle(state, "cancelled", (m) => ({ ...m, error: true, stopped: true, note: STOPPED }));
      }
      if (end.kind === "failed") return settle(state, "failed", (m) => ({ ...m, error: true, note: end.note }));
      // The transport saw `done`; settle so an end never leaves the reply active.
      return settle(state, "completed");
    }
  }
}
