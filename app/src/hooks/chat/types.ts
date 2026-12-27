/** A cited page and its content hash when the answer was written. */
export interface CitedSource {
  id: string;
  hash: string;
}

export interface Grounding {
  cited: string[];
  pagesRead: string[];
  ungrounded: string[];
  /** Cited and read, but the claim beside the citation was not found in the page. */
  unsupported?: string[];
  /** Kept with the message so a later check can tell a cited page has changed. */
  sources?: CitedSource[];
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  streaming: boolean;
  /** Reply did not complete (failed, stopped, or cut off); excluded from history. */
  error?: boolean;
  /** The user pressed stop; `note` is not an error in that case. */
  stopped?: boolean;
  /** Status line shown under the reply: why it is incomplete. Kept out of `content`. */
  note?: string;
  grounding?: Grounding;
  /** Telemetry row id from the `done` event; present means the answer can be rated. */
  answerId?: string;
}
