import { describe, expect, it } from "vitest";
import { chatReducer, initialChatState, isActive, STOPPED, type ChatAction, type ChatState, type StreamStatus } from "../chatReducer";
import type { ChatStreamEvent } from "../sseTransport";

const ID = 1;
const token = (content: string): ChatAction => ({ type: "event", requestId: ID, event: { type: "token", content } });
const grounding: ChatStreamEvent = {
  type: "grounding",
  cited: ["rag"],
  pages_read: ["rag"],
  ungrounded: [],
  unsupported: [],
  sources: [{ id: "rag", hash: "h" }],
};
const ground: ChatAction = { type: "event", requestId: ID, event: grounding };
const done = (answer_id?: string | null): ChatAction => ({ type: "event", requestId: ID, event: { type: "done", answer_id } });
const highlight: ChatAction = { type: "event", requestId: ID, event: { type: "highlight", pages: ["rag"] } };
const send: ChatAction = { type: "send", requestId: ID, query: "q", now: 100 };
const open: ChatAction = { type: "open", requestId: ID };
const cancel: ChatAction = { type: "cancel", requestId: ID };
const failed: ChatAction = { type: "end", requestId: ID, end: { kind: "failed", note: "boom" } };
const aborted: ChatAction = { type: "end", requestId: ID, end: { kind: "aborted" } };
const completedEnd: ChatAction = { type: "end", requestId: ID, end: { kind: "completed" } };

const run = (...actions: ChatAction[]) => actions.reduce(chatReducer, initialChatState);
const last = (s: ChatState) => s.messages[s.messages.length - 1];

/** A state in each status, reached through legal transitions only. */
const reach: Record<StreamStatus, () => ChatState> = {
  idle: () => initialChatState,
  connecting: () => run(send),
  streaming: () => run(send, open, token("part")),
  grounding: () => run(send, open, token("part"), ground),
  completed: () => run(send, open, token("part"), ground, done("a1")),
  cancelled: () => run(send, open, token("part"), cancel),
  failed: () => run(send, open, token("part"), failed),
};

describe("chatReducer legal transitions", () => {
  it("idle → connecting on send, adding the user message and an empty streaming reply", () => {
    const s = run(send);
    expect(s.status).toBe("connecting");
    expect(s.requestId).toBe(ID);
    expect(s.messages).toEqual([
      { id: "u-100-1", role: "user", content: "q", streaming: false },
      { id: "a-100-1", role: "assistant", content: "", streaming: true },
    ]);
  });

  it("connecting → streaming on open", () => {
    expect(run(send, open).status).toBe("streaming");
  });

  it("streaming appends tokens", () => {
    const s = run(send, open, token("a"), token("b"));
    expect(s.status).toBe("streaming");
    expect(last(s)).toMatchObject({ content: "ab", streaming: true });
  });

  it("streaming → grounding stores the grounding in camelCase", () => {
    const s = reach.grounding();
    expect(s.status).toBe("grounding");
    expect(last(s).grounding).toEqual({
      cited: ["rag"],
      pagesRead: ["rag"],
      ungrounded: [],
      unsupported: [],
      sources: [{ id: "rag", hash: "h" }],
    });
    expect(last(s).streaming).toBe(true);
  });

  it("grounding → completed on done, with the answer id", () => {
    const s = reach.completed();
    expect(s.status).toBe("completed");
    expect(last(s)).toMatchObject({ content: "part", streaming: false, answerId: "a1" });
    expect(last(s).error).toBeUndefined();
  });

  it("streaming → completed on done without grounding", () => {
    const s = run(send, open, done());
    expect(s.status).toBe("completed");
    expect(last(s).streaming).toBe(false);
    expect(last(s)).not.toHaveProperty("answerId");
  });

  it("an empty or null answer id is not stored", () => {
    expect(last(run(send, open, done(""))).answerId).toBeUndefined();
    expect(last(run(send, open, done(null))).answerId).toBeUndefined();
  });

  it("highlight changes nothing", () => {
    for (const status of ["streaming", "grounding"] as const) {
      const s = reach[status]();
      expect(chatReducer(s, highlight)).toBe(s);
    }
  });

  it.each(["connecting", "streaming", "grounding"] as const)("%s → cancelled on stop, keeping partial text", (status) => {
    const before = reach[status]();
    const s = chatReducer(before, cancel);
    expect(s.status).toBe("cancelled");
    expect(last(s)).toMatchObject({
      content: last(before).content,
      streaming: false,
      error: true,
      stopped: true,
      note: STOPPED,
    });
  });

  it.each(["connecting", "streaming", "grounding"] as const)("%s → cancelled when the transport reports abort", (status) => {
    const s = chatReducer(reach[status](), aborted);
    expect(s.status).toBe("cancelled");
    expect(last(s)).toMatchObject({ stopped: true, note: STOPPED, streaming: false });
  });

  it.each(["connecting", "streaming", "grounding"] as const)("%s → failed, keeping partial text", (status) => {
    const before = reach[status]();
    const s = chatReducer(before, failed);
    expect(s.status).toBe("failed");
    expect(last(s)).toMatchObject({ content: last(before).content, streaming: false, error: true, note: "boom" });
    expect(last(s).stopped).toBeUndefined();
  });

  it("a dropped connection after partial text ends in failed with the text kept", () => {
    const s = run(send, open, token("half"), failed);
    expect(s.status).toBe("failed");
    expect(last(s)).toMatchObject({ content: "half", error: true, note: "boom" });
  });

  it("a completed end while still active settles as completed", () => {
    const s = chatReducer(reach.streaming(), completedEnd);
    expect(s.status).toBe("completed");
    expect(last(s).streaming).toBe(false);
  });

  it.each(["completed", "cancelled", "failed"] as const)("%s → connecting on the next send, keeping the transcript", (status) => {
    const before = reach[status]();
    const s = chatReducer(before, { type: "send", requestId: 2, query: "next", now: 200 });
    expect(s.status).toBe("connecting");
    expect(s.requestId).toBe(2);
    expect(s.messages).toHaveLength(4);
    expect(s.messages.slice(0, 2)).toEqual(before.messages);
  });

  it.each(Object.keys(reach) as StreamStatus[])("%s → idle on clear, emptying the transcript", (status) => {
    expect(chatReducer(reach[status](), { type: "clear" })).toEqual(initialChatState);
  });
});

describe("chatReducer illegal transitions are ignored", () => {
  const terminal = ["idle", "completed", "cancelled", "failed"] as const;
  const requestActions: [string, ChatAction][] = [
    ["open", open],
    ["token", token("x")],
    ["grounding", ground],
    ["done", done("z")],
    ["cancel", cancel],
    ["failed end", failed],
    ["aborted end", aborted],
    ["completed end", completedEnd],
  ];

  for (const status of terminal) {
    it.each(requestActions)(`${status} ignores %s`, (_name, action) => {
      const s = reach[status]();
      expect(chatReducer(s, action)).toBe(s);
    });
  }

  it.each(["connecting", "streaming", "grounding"] as const)("%s ignores a second send", (status) => {
    const s = reach[status]();
    expect(chatReducer(s, { type: "send", requestId: 2, query: "again", now: 1 })).toBe(s);
  });

  it("connecting ignores events before open", () => {
    const s = reach.connecting();
    for (const action of [token("x"), ground, done("z")]) expect(chatReducer(s, action)).toBe(s);
  });

  it("streaming and grounding ignore a repeated open", () => {
    for (const status of ["streaming", "grounding"] as const) {
      const s = reach[status]();
      expect(chatReducer(s, open)).toBe(s);
    }
  });

  it("grounding ignores a token and a second grounding", () => {
    const s = reach.grounding();
    expect(chatReducer(s, token("late"))).toBe(s);
    expect(chatReducer(s, ground)).toBe(s);
  });

  it("a token after cancel does not touch the message", () => {
    const s = reach.cancelled();
    expect(chatReducer(s, token("late"))).toBe(s);
    expect(last(s).content).toBe("part");
  });

  it("actions for a stale request are ignored", () => {
    const s = run(send, open);
    const stale = 99;
    for (const action of [
      { type: "open", requestId: stale },
      { type: "event", requestId: stale, event: { type: "token", content: "x" } },
      { type: "cancel", requestId: stale },
      { type: "end", requestId: stale, end: { kind: "failed", note: "x" } },
    ] as ChatAction[]) {
      expect(chatReducer(s, action)).toBe(s);
    }
  });

  it("actions from a request cleared away are ignored", () => {
    const s = run(send, open, { type: "clear" });
    expect(chatReducer(s, token("x"))).toBe(s);
    expect(chatReducer(s, aborted)).toBe(s);
  });
});

describe("isActive", () => {
  it("is true only while a reply is in flight", () => {
    const active = (Object.keys(reach) as StreamStatus[]).filter(isActive);
    expect(active).toEqual(["connecting", "streaming", "grounding"]);
  });
});
