import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeAll, describe, expect, it, vi } from "vitest";
import { ChatPanel } from "../ChatPanel";
import type { ChatMessage } from "../../hooks/useChatStream";

afterEach(cleanup);
// jsdom has no layout, so no scrollIntoView.
beforeAll(() => {
  Element.prototype.scrollIntoView = vi.fn();
});

const base = { onSend: () => {}, onClearHighlights: () => {} };
const reply = (extra: Partial<ChatMessage>): ChatMessage => ({
  id: "a1",
  role: "assistant",
  content: "",
  streaming: false,
  ...extra,
});

describe("ChatPanel", () => {
  it("hides stop and clear until the host wires them", () => {
    render(<ChatPanel {...base} messages={[]} streaming />);
    expect(screen.queryByRole("button", { name: "Stop generating" })).toBeNull();
    expect(screen.queryByRole("button", { name: "Clear conversation" })).toBeNull();
    expect(screen.getByRole("log")).toHaveAttribute("aria-live", "polite");
    expect(screen.getByLabelText("Ask the librarian")).toBeInTheDocument();
  });

  it("minimizes to its header and opens again", () => {
    render(<ChatPanel {...base} messages={[reply({ content: "x" })]} streaming={false} />);
    const toggle = screen.getByRole("button", { name: /Ask the Librarian/ });
    expect(toggle).toHaveAttribute("aria-expanded", "true");
    fireEvent.click(toggle);
    expect(toggle).toHaveAttribute("aria-expanded", "false");
    expect(screen.queryByRole("log")).toBeNull();
    expect(screen.queryByLabelText("Ask the librarian")).toBeNull();
    fireEvent.click(toggle);
    expect(screen.getByRole("log")).toBeInTheDocument();
  });

  it("swaps send for stop while streaming and calls onStop", () => {
    const onStop = vi.fn();
    render(<ChatPanel {...base} messages={[reply({ streaming: true })]} streaming onStop={onStop} />);
    expect(screen.queryByRole("button", { name: "Send" })).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Stop generating" }));
    expect(onStop).toHaveBeenCalled();
  });

  it("clear is disabled when empty and clears otherwise", () => {
    const onClear = vi.fn();
    const { rerender } = render(<ChatPanel {...base} messages={[]} streaming={false} onClear={onClear} />);
    expect(screen.getByRole("button", { name: "Clear conversation" })).toBeDisabled();
    rerender(<ChatPanel {...base} messages={[reply({ content: "x" })]} streaming={false} onClear={onClear} />);
    fireEvent.click(screen.getByRole("button", { name: "Clear conversation" }));
    expect(onClear).toHaveBeenCalled();
  });

  it("shows the stopped note with the partial text, and grounding ids as chips", () => {
    const onOpenPage = vi.fn();
    render(
      <ChatPanel
        {...base}
        streaming={false}
        onOpenPage={onOpenPage}
        messages={[
          reply({ id: "a1", content: "partial **bold**", error: true, stopped: true, note: "stopped" }),
          reply({
            id: "a2",
            content: "answer [page:x]",
            grounding: { cited: ["x", "y"], pagesRead: ["x"], ungrounded: ["y"] },
          }),
        ]}
      />
    );
    expect(screen.getByText("stopped")).toBeInTheDocument();
    expect(screen.getByText("bold").tagName).toBe("STRONG");
    expect(screen.getAllByRole("button", { name: "Open page x" })).toHaveLength(2);
    fireEvent.click(screen.getByRole("button", { name: /Open page y/ }));
    expect(onOpenPage).toHaveBeenCalledWith("y");
  });

  it("keeps user messages as plain text", () => {
    render(
      <ChatPanel
        {...base}
        streaming={false}
        messages={[{ id: "u1", role: "user", content: "**not bold** [page:z]", streaming: false }]}
      />
    );
    expect(screen.getByText("**not bold** [page:z]")).toBeInTheDocument();
  });
});

describe("ChatPanel rating row", () => {
  it("shows ratings only on finished answers that have an answerId", () => {
    const { rerender } = render(<ChatPanel {...base} messages={[reply({ content: "hi" })]} streaming={false} />);
    expect(screen.queryByRole("button", { name: "Good answer" })).toBeNull();
    rerender(<ChatPanel {...base} messages={[reply({ content: "hi", answerId: "abc" })]} streaming={false} />);
    expect(screen.getByRole("button", { name: "Good answer" })).toBeInTheDocument();
    rerender(<ChatPanel {...base} messages={[reply({ content: "hi", answerId: "abc", streaming: true })]} streaming />);
    expect(screen.queryByRole("button", { name: "Good answer" })).toBeNull();
  });
});

describe("ChatPanel accessibility contract", () => {
  it("labels the input and the send button, and says it is waiting while streaming", () => {
    const { rerender } = render(<ChatPanel {...base} messages={[]} streaming={false} />);
    expect(screen.getByRole("textbox", { name: "Ask the librarian" })).toBeEnabled();
    expect(screen.getByRole("button", { name: "Send" })).toBeDisabled();
    rerender(<ChatPanel {...base} messages={[]} streaming onStop={() => {}} />);
    expect(screen.getByRole("textbox", { name: "Ask the librarian" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "Stop generating" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Send" })).toBeNull();
    rerender(<ChatPanel {...base} messages={[]} streaming />);
    expect(screen.getByRole("button", { name: "Waiting for reply" })).toBeDisabled();
  });

  it("keeps the streamed answer inside the polite log and hides the decorative cursor", () => {
    render(<ChatPanel {...base} messages={[reply({ content: "partial", streaming: true })]} streaming />);
    const log = screen.getByRole("log", { name: "Conversation" });
    expect(log).toHaveAttribute("aria-live", "polite");
    expect(log).toHaveTextContent("partial");
    expect(log.querySelector(".chat-cursor")).toHaveAttribute("aria-hidden", "true");
  });

  it("announces an error note as an alert but a user-requested stop quietly", () => {
    render(
      <ChatPanel
        {...base}
        streaming={false}
        messages={[
          reply({ id: "e", content: "x", note: "Something broke", error: true }),
          reply({ id: "s", content: "y", note: "Stopped", stopped: true }),
        ]}
      />,
    );
    expect(screen.getByRole("alert")).toHaveTextContent("Something broke");
    expect(screen.queryByRole("alert", { name: /Stopped/ })).toBeNull();
    expect(screen.getAllByRole("alert")).toHaveLength(1);
  });

  it("labels the minimise toggle's state and the clear button", () => {
    render(<ChatPanel {...base} messages={[reply({ content: "x" })]} streaming={false} onClear={() => {}} />);
    expect(screen.getByRole("button", { name: /Ask the Librarian/ })).toHaveAttribute("aria-expanded", "true");
    expect(screen.getByRole("button", { name: "Clear conversation" })).toBeEnabled();
  });
});
