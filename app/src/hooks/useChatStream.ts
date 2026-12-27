import { useState, useCallback, useEffect, useRef } from "react";
import { chatReducer, initialChatState, isActive, type ChatAction, type ChatState } from "./chat/chatReducer";
import { streamChat } from "./chat/sseTransport";
import type { ChatMessage } from "./chat/types";

export type { ChatMessage, CitedSource, Grounding } from "./chat/types";
export type { StreamStatus } from "./chat/chatReducer";
export { STOPPED } from "./chat/chatReducer";
export { createSseParser, describeHttpError, EARLY_CLOSE, NETWORK_ERROR } from "./chat/sseTransport";

/** The lab open beside the chat (POST /api/chat/stream `lab`): the server builds the agent's brief from it. */
export interface LabChatContext {
  id: string;
  /** The editor's files, practice-relative path → text. */
  files: Record<string, string>;
  /** The last run's output, and its exit status when it finished. */
  output: string;
  exit: number | null;
}

/** What the user is studying beside the chat (POST /api/chat/stream `study`), by catalog id only:
 * a flashcard, a quiz question or a lesson. `revealed` once the question is answered. */
export interface StudyChatContext {
  deck?: string;
  card?: string;
  quiz?: string;
  question?: string;
  lesson?: string;
  revealed?: boolean;
}

/** What one send carries beside the query: the open lab or study item, if any. */
export interface ChatContext {
  lab?: LabChatContext;
  study?: StudyChatContext;
}

interface HistoryTurn {
  role: "user" | "assistant";
  content: string;
}

// Prior turns sent with each query. Only completed user→assistant pairs go out: an
// errored, stopped or empty reply drops its pair, so the transcript alternates and ends
// on "assistant" — the shape POST /api/chat/stream validates. The backend trims to its
// own turn/char bounds; the client also caps at MAX_HISTORY_MESSAGES so a long session does
// not resend its whole transcript (display history is untouched).
export const MAX_HISTORY_MESSAGES = 20;

export function toHistory(messages: ChatMessage[]): HistoryTurn[] {
  const turns: HistoryTurn[] = [];
  for (let i = 0; i + 1 < messages.length; i++) {
    const u = messages[i];
    const a = messages[i + 1];
    if (u.role !== "user" || a.role !== "assistant") continue;
    if (a.error || a.streaming || !a.content.trim() || !u.content.trim()) continue;
    turns.push({ role: "user", content: u.content }, { role: "assistant", content: a.content });
    i++;
  }
  return turns.slice(-MAX_HISTORY_MESSAGES);
}

export function useChatStream(onHighlight: (pages: string[]) => void) {
  const [state, setState] = useState<ChatState>(initialChatState);

  // The reducer runs here, synchronously, so sendQuery/stop/clear see the current status
  // and keep one identity for the hook's life instead of changing on every token.
  const stateRef = useRef<ChatState>(initialChatState);
  const onHighlightRef = useRef(onHighlight);
  const controllerRef = useRef<AbortController | null>(null);
  const requestSeq = useRef(0);

  useEffect(() => {
    onHighlightRef.current = onHighlight;
  }, [onHighlight]);

  const dispatch = useCallback((action: ChatAction) => {
    const next = chatReducer(stateRef.current, action);
    if (next === stateRef.current) return;
    stateRef.current = next;
    setState(next);
  }, []);

  const sendQuery = useCallback(
    async (query: string, context?: ChatContext | null) => {
      if (isActive(stateRef.current.status)) return;
      const requestId = ++requestSeq.current;
      const history = toHistory(stateRef.current.messages);
      dispatch({ type: "send", requestId, query, now: Date.now() });

      const controller = new AbortController();
      controllerRef.current = controller;
      const isCurrent = () => stateRef.current.requestId === requestId && isActive(stateRef.current.status);

      const end = await streamChat({
        body: { query, history, ...context },
        signal: controller.signal,
        onOpen: () => dispatch({ type: "open", requestId }),
        onEvent: (event) => {
          if (event.type === "highlight") {
            if (isCurrent()) onHighlightRef.current(event.pages);
            return;
          }
          dispatch({ type: "event", requestId, event });
        },
      });
      dispatch({ type: "end", requestId, end });
      if (controllerRef.current === controller) controllerRef.current = null;
    },
    [dispatch],
  );

  const stop = useCallback(() => {
    const { requestId } = stateRef.current;
    controllerRef.current?.abort();
    if (requestId !== null) dispatch({ type: "cancel", requestId });
  }, [dispatch]);

  const clear = useCallback(() => {
    controllerRef.current?.abort();
    controllerRef.current = null;
    dispatch({ type: "clear" });
  }, [dispatch]);

  return {
    messages: state.messages,
    streaming: isActive(state.status),
    status: state.status,
    sendQuery,
    stop,
    clear,
  };
}
