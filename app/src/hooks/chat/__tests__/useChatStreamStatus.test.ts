import { act, renderHook, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { useChatStream, type ChatMessage } from "../../useChatStream";

const enc = new TextEncoder();
const frame = (e: object) => `data: ${JSON.stringify(e)}\n\n`;

/** A response body we push into by hand; abort does NOT error it, so late chunks still arrive. */
function controlledResponse() {
  let ctrl!: ReadableStreamDefaultController<Uint8Array>;
  const body = new ReadableStream<Uint8Array>({
    start(c) {
      ctrl = c;
    },
  });
  return {
    response: new Response(body, { status: 200 }),
    push: (s: string) => ctrl.enqueue(enc.encode(s)),
    close: () => ctrl.close(),
  };
}

const assistant = (r: { current: { messages: ChatMessage[] } }) => r.current.messages[r.current.messages.length - 1];

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("useChatStream status", () => {
  it("moves idle → connecting → streaming → grounding → completed", async () => {
    let stream!: ReturnType<typeof controlledResponse>;
    let respond!: (r: Response) => void;
    vi.stubGlobal(
      "fetch",
      vi.fn(
        () =>
          new Promise<Response>((resolve) => {
            stream = controlledResponse();
            respond = resolve;
          })
      )
    );
    const { result } = renderHook(() => useChatStream(() => {}));
    expect(result.current.status).toBe("idle");
    let pending!: Promise<void>;
    act(() => {
      pending = result.current.sendQuery("q");
    });
    expect(result.current.status).toBe("connecting");
    expect(result.current.streaming).toBe(true);

    await act(async () => respond(stream.response));
    await waitFor(() => expect(result.current.status).toBe("streaming"));
    await act(async () => stream.push(frame({ type: "token", content: "a" })));
    await act(async () => stream.push(frame({ type: "grounding", cited: [], pages_read: [], ungrounded: [] })));
    await waitFor(() => expect(result.current.status).toBe("grounding"));
    expect(result.current.streaming).toBe(true);

    await act(async () => {
      stream.push(frame({ type: "done" }));
      await pending;
    });
    expect(result.current.status).toBe("completed");
    expect(result.current.streaming).toBe(false);
  });

  it("a token that arrives after stop does not change the reply, and no highlight fires", async () => {
    let stream!: ReturnType<typeof controlledResponse>;
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => {
        stream = controlledResponse();
        return stream.response;
      })
    );
    const onHighlight = vi.fn();
    const { result } = renderHook(() => useChatStream(onHighlight));
    let pending!: Promise<void>;
    act(() => {
      pending = result.current.sendQuery("q");
    });
    await waitFor(() => expect(result.current.status).toBe("streaming"));
    await act(async () => stream.push(frame({ type: "token", content: "part" })));
    await waitFor(() => expect(assistant(result).content).toBe("part"));

    act(() => result.current.stop());
    expect(result.current.status).toBe("cancelled");
    expect(result.current.streaming).toBe(false);

    await act(async () => {
      stream.push(frame({ type: "token", content: " late" }) + frame({ type: "highlight", pages: ["p"] }));
      stream.close();
      await pending;
    });
    expect(result.current.status).toBe("cancelled");
    expect(assistant(result)).toMatchObject({ content: "part", stopped: true, streaming: false });
    expect(onHighlight).not.toHaveBeenCalled();
  });

  it("a dropped connection after partial text ends failed with the text kept", async () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    vi.stubGlobal(
      "fetch",
      vi.fn(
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
      )
    );
    const { result } = renderHook(() => useChatStream(() => {}));
    await act(() => result.current.sendQuery("q"));
    expect(result.current.status).toBe("failed");
    expect(assistant(result)).toMatchObject({ content: "half", error: true, streaming: false });
  });

  it("clear returns to idle", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(`${frame({ type: "done" })}`)));
    const { result } = renderHook(() => useChatStream(() => {}));
    await act(() => result.current.sendQuery("q"));
    expect(result.current.status).toBe("completed");
    act(() => result.current.clear());
    expect(result.current.status).toBe("idle");
    expect(result.current.messages).toEqual([]);
  });
});
