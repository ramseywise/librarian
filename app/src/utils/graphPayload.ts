import type { Node } from "@xyflow/react";
import type { GraphPayload, WikiEdgeData, WikiNodeData } from "../types";
import { graphSocketMessageSchema, type AtlasPayload } from "../schemas/graph";

/** WebSocket URL on the page's own origin; Vite proxies `/ws` to the API (ws: true). */
export function wsUrl(loc: Pick<Location, "protocol" | "host">): string {
  const proto = loc.protocol === "https:" ? "wss:" : "ws:";
  return `${proto}//${loc.host}/ws`;
}

/** Domain list from nodes' primary directory, sorted, excluding `private`. */
export function deriveDomains(nodes: Pick<Node<WikiNodeData>, "data">[]): string[] {
  const set = new Set<string>();
  for (const n of nodes) {
    const d = n.data.domain[0];
    if (d && d !== "private") set.add(d);
  }
  return [...set].sort();
}

/**
 * Each node's topic within its directory: the one tag it carries from `topics[domain]`, with its
 * place in that list, so the map can shade the directory colour by topic. Nodes are copied.
 */
export function withTopics<N extends Pick<Node<WikiNodeData>, "data">>(nodes: N[], topics: Record<string, string[]>): N[] {
  if (!Object.keys(topics).length) return nodes;
  return nodes.map((n) => {
    const list = topics[n.data.domain[0] ?? ""];
    if (!list?.length) return n;
    const topicIndex = list.findIndex((t) => n.data.tags.includes(t));
    if (topicIndex < 0) return n;
    return { ...n, data: { ...n.data, topic: list[topicIndex], topicIndex, topicCount: list.length } };
  });
}

/**
 * Parse a WebSocket message into a GraphPayload. The socket carries one message type,
 * `graph_update`, validated as a strict discriminated union: a message that is not JSON, names
 * another `type` or has the wrong shape yields null, and `onInvalid` hears why. Works with both
 * the new server shape (`{nodes, edges, domains}`, wikilink edges only) and the old one (no
 * `domains`, tag-shared edges inline): edges are always narrowed to wikilinks and tag-shared
 * edges are recomputed client-side.
 */
export function parseGraphMessage(raw: string, onInvalid?: (reason: string) => void): GraphPayload | null {
  let msg: unknown;
  try {
    msg = JSON.parse(raw);
  } catch {
    onInvalid?.("the message was not JSON");
    return null;
  }
  const parsed = graphSocketMessageSchema.safeParse(msg);
  if (!parsed.success) {
    onInvalid?.(parsed.error.issues[0]?.message ?? "unexpected message");
    return null;
  }
  const { nodes, edges, domains, areas, topics } = parsed.data.data;
  return {
    nodes: withTopics(nodes, topics ?? {}),
    edges: edges.filter((e) => e.data?.edgeType === "wikilink"),
    domains: domains ? domains.filter((d) => d !== "private") : deriveDomains(nodes),
    areas: areas ?? [],
    topics: topics ?? {},
  };
}

/** GET /api/graph/atlas: the pages without summaries, wikilinks as index pairs. */
export type { AtlasPayload };

/** The atlas payload as a GraphPayload, with empty summaries until the full graph arrives. */
export function fromAtlas(a: AtlasPayload): GraphPayload {
  const nodes = a.nodes.map((n) => ({
    id: n.id,
    type: "wikiNode",
    position: { x: 0, y: 0 },
    data: {
      title: n.title,
      tags: n.tags,
      domain: [n.domain],
      typeTag: n.typeTag,
      summary: "",
      updated: "",
      path: `${n.domain}/${n.id}.md`,
      dimmed: false,
    },
  })) as Node<WikiNodeData>[];
  const edges = a.links.flatMap(([s, t, relationship]) => {
    const source = nodes[s]?.id;
    const target = nodes[t]?.id;
    if (!source || !target) return [];
    const data: WikiEdgeData = relationship ? { edgeType: "wikilink", relationship } : { edgeType: "wikilink" };
    return [{ id: `wl:${source}->${target}`, source, target, data }];
  });
  const topics = a.topics ?? {};
  return {
    nodes: withTopics(nodes, topics),
    edges,
    domains: a.domains.filter((d) => d !== "private"),
    areas: a.areas ?? [],
    topics,
  };
}
