import { afterEach, describe, expect, it, vi } from "vitest";
import {
  createSseParser,
  streamChat,
  validateChatEvent,
  EARLY_CLOSE,
  NETWORK_ERROR,
  type ChatStreamEvent,
} from "../sseTransport";

const enc = new TextEncoder();
const frame = (e: object) => `data: ${JSON.stringify(e)}\n\n`;

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("createSseParser", () => {
  const collect = () => {
    const events: Record<string, unknown>[] = [];
    return { events, parser: createSseParser((e) => events.push(e)) };
  };

  it("joins an event split at every possible chunk boundary", () => {
    const text = frame({ type: "token", content: "héllo" });
    for (let cut = 1; cut < text.length; cut++) {
      const { events, parser } = collect();
      parser.push(text.slice(0, cut));
      parser.push(text.slice(cut));
      expect(events).toEqual([{ type: "token", content: "héllo" }]);
    }
  });

  it("emits every event in a chunk that holds several, in order", () => {
    const { events, parser } = collect();
    parser.push(frame({ type: "token", content: "a" }) + frame({ type: "token", content: "b" }) + frame({ type: "done" }));
    expect(events).toEqual([{ type: "token", content: "a" }, { type: "token", content: "b" }, { type: "done" }]);
  });

  it("handles CRLF line endings, a split CRLF and data: without the space", () => {
    const { events, parser } = collect();
    parser.push('data:{"type":"token","content":"a"}\r');
    parser.push('\n\r\ndata: {"type":"done"}\r\n');
    expect(events).toEqual([{ type: "token", content: "a" }, { type: "done" }]);
  });

  it("holds a final line without a newline until end()", () => {
    const { events, parser } = collect();
    parser.push('data: {"type":"done"}');
    expect(events).toEqual([]);
    parser.end();
    expect(events).toEqual([{ type: "done" }]);
    parser.end();
    expect(events).toHaveLength(1);
  });

  it("skips a malformed frame with a warning and keeps parsing", () => {
    const warn = vi.spyOn(console, "warn").mockImplementation(() => {});
    const { events, parser } = collect();
    parser.push('data: {"type":"tok\n' + frame({ type: "done" }));
    expect(events).toEqual([{ type: "done" }]);
    expect(warn).toHaveBeenCalledTimes(1);
  });

  it("ignores comments, other fields and JSON that is not an object", () => {
    const { events, parser } = collect();
    parser.push(': keep-alive\nid: 3\nretry: 10\ndata: 42\ndata: null\ndata: "s"\n\n');
    expect(events).toEqual([]);
  });
});

describe("validateChatEvent", () => {
  it("accepts each contract event", () => {
    expect(validateChatEvent({ type: "token", content: "a" })).toEqual({ type: "token", content: "a" });
    expect(validateChatEvent({ type: "highlight", pages: ["p"] })).toEqual({ type: "highlight", pages: ["p"] });
    expect(validateChatEvent({ type: "done", answer_id: "x" })).toEqual({ type: "done", answer_id: "x" });
    expect(validateChatEvent({ type: "done", answer_id: null })).toEqual({ type: "done", answer_id: null });
  });

  it("fills grounding's optional lists and drops extra fields", () => {
    expect(
      validateChatEvent({ type: "grounding", cited: [], pages_read: ["a"], ungrounded: [], support: { checked: 0 } })
    ).toEqual({ type: "grounding", cited: [], pages_read: ["a"], ungrounded: [], unsupported: [], sources: [] });
  });

  it("skips an unknown type silently", () => {
    const warn = vi.spyOn(console, "warn").mockImplementation(() => {});
    expect(validateChatEvent({ type: "tool_result" })).toBeNull();
    expect(validateChatEvent({ content: "no type" })).toBeNull();
    expect(validateChatEvent({ type: "constructor" })).toBeNull();
    expect(warn).not.toHaveBeenCalled();
  });

  it("skips a known type with the wrong shape, with a warning", () => {
    const warn = vi.spyOn(console, "warn").mockImplementation(() => {});
    expect(validateChatEvent({ type: "token", content: 3 })).toBeNull();
    expect(validateChatEvent({ type: "grounding", cited: "rag" })).toBeNull();
    expect(validateChatEvent({ type: "highlight" })).toBeNull();
    expect(warn).toHaveBeenCalledTimes(3);
    expect(String(warn.mock.calls[0][0])).toContain("token");
  });
});

function streamResponse(chunks: string[], status = 200) {
  return new Response(
    new ReadableStream<Uint8Array>({
      start(c) {
        chunks.forEach((s) => c.enqueue(enc.encode(s)));
        c.close();
      },
    }),
    { status }
  );
}

async function run(fetchImpl: (url: string, init?: RequestInit) => Promise<Response>, controller = new AbortController()) {
  vi.stubGlobal("fetch", vi.fn(fetchImpl));
  const events: ChatStreamEvent[] = [];
  const onOpen = vi.fn();
  const end = await streamChat({ body: { query: "q" }, signal: controller.signal, onOpen, onEvent: (e) => events.push(e) });
  return { end, events, onOpen };
}

describe("streamChat", () => {
  it("delivers validated events and completes on done", async () => {
    vi.spyOn(console, "warn").mockImplementation(() => {});
    const { end, events, onOpen } = await run(async () =>
      streamResponse([
        frame({ type: "token", content: "a" }).slice(0, 7),
        frame({ type: "token", content: "a" }).slice(7) + frame({ type: "token", content: 1 }),
        frame({ type: "grounding", cited: [], pages_read: [], ungrounded: [] }),
        frame({ type: "done", answer_id: "id" }),
      ])
    );
    expect(onOpen).toHaveBeenCalledTimes(1);
    expect(end).toEqual({ kind: "completed" });
    expect(events.map((e) => e.type)).toEqual(["token", "grounding", "done"]);
  });

  it("delivers nothing after done", async () => {
    const { end, events } = await run(async () =>
      streamResponse([frame({ type: "done" }) + frame({ type: "token", content: "late" })])
    );
    expect(end).toEqual({ kind: "completed" });
    expect(events).toEqual([{ type: "done" }]);
  });

  it("posts the body as JSON", async () => {
    const { end } = await run(async () => streamResponse([frame({ type: "done" })]));
    expect(end.kind).toBe("completed");
    const [url, init] = vi.mocked(fetch).mock.calls[0];
    expect(url).toBe("/api/chat/stream");
    expect(init).toMatchObject({ method: "POST", body: '{"query":"q"}' });
  });

  it("fails with an early close when the stream ends without done", async () => {
    const { end, events } = await run(async () => streamResponse([frame({ type: "token", content: "half" })]));
    expect(end).toEqual({ kind: "failed", note: EARLY_CLOSE });
    expect(events).toEqual([{ type: "token", content: "half" }]);
  });

  it("fails with an early close when the connection drops mid-stream", async () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    const { end, events } = await run(
      async () =>
        new Response(
          new ReadableStream<Uint8Array>({
            start(c) {
              c.enqueue(enc.encode(frame({ type: "token", content: "half" })));
            },
            pull(c) {
              if (c.desiredSize !== null && c.desiredSize > 0) c.error(new TypeError("network"));
            },
          })
        )
    );
    expect(end).toEqual({ kind: "failed", note: EARLY_CLOSE });
    expect(events).toEqual([{ type: "token", content: "half" }]);
  });

  it("fails with a network error when fetch rejects, without opening", async () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    const { end, onOpen } = await run(async () => Promise.reject(new TypeError("Failed to fetch")));
    expect(end).toEqual({ kind: "failed", note: NETWORK_ERROR });
    expect(onOpen).not.toHaveBeenCalled();
  });

  it("fails with the HTTP error message, without opening", async () => {
    const { end, onOpen } = await run(async () => Response.json({ detail: "history must alternate" }, { status: 400 }));
    expect(end).toEqual({ kind: "failed", note: "history must alternate" });
    expect(onOpen).not.toHaveBeenCalled();
  });

  it("reports abort before the response arrives", async () => {
    const controller = new AbortController();
    const { end } = await run(
      (_u, init) =>
        new Promise((_resolve, reject) => {
          init?.signal?.addEventListener("abort", () => reject(new DOMException("aborted", "AbortError")));
          controller.abort();
        }),
      controller
    );
    expect(end).toEqual({ kind: "aborted" });
  });

  it("reports abort mid-stream after delivering the partial events", async () => {
    const controller = new AbortController();
    const events: ChatStreamEvent[] = [];
    vi.stubGlobal(
      "fetch",
      vi.fn(async (_u: string, init?: RequestInit) => {
        let ctrl!: ReadableStreamDefaultController<Uint8Array>;
        const body = new ReadableStream<Uint8Array>({
          start(c) {
            ctrl = c;
          },
        });
        init?.signal?.addEventListener("abort", () => ctrl.error(new DOMException("aborted", "AbortError")));
        ctrl.enqueue(enc.encode(frame({ type: "token", content: "part" })));
        return new Response(body);
      })
    );
    const pending = streamChat({
      body: {},
      signal: controller.signal,
      onOpen: () => {},
      onEvent: (e) => {
        events.push(e);
        controller.abort();
      },
    });
    expect(await pending).toEqual({ kind: "aborted" });
    expect(events).toEqual([{ type: "token", content: "part" }]);
  });
});
