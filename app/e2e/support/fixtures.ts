/** Small synthetic wiki: two directories, nine pages, a few links. Nothing from a real wiki. */
import type { AtlasPayload } from "../../src/schemas/graph";

const PAGES: { id: string; title: string; domain: string; tags: string[] }[] = [
  { id: "alpha-one", title: "Alpha One", domain: "alpha", tags: ["alpha", "concept"] },
  { id: "alpha-two", title: "Alpha Two", domain: "alpha", tags: ["alpha", "concept"] },
  { id: "alpha-three", title: "Alpha Three", domain: "alpha", tags: ["alpha", "pattern"] },
  { id: "alpha-four", title: "Alpha Four", domain: "alpha", tags: ["alpha", "concept"] },
  { id: "beta-one", title: "Beta One", domain: "beta", tags: ["beta", "concept"] },
  { id: "beta-two", title: "Beta Two", domain: "beta", tags: ["beta", "reference"] },
  { id: "beta-three", title: "Beta Three", domain: "beta", tags: ["beta", "concept"] },
  { id: "beta-four", title: "Beta Four", domain: "beta", tags: ["beta", "pattern"] },
  { id: "beta-five", title: "Beta Five", domain: "beta", tags: ["beta", "concept"] },
];

const LINKS: [string, string][] = [
  ["alpha-one", "alpha-two"],
  ["alpha-one", "alpha-three"],
  ["alpha-two", "alpha-four"],
  ["alpha-one", "beta-one"],
  ["beta-one", "beta-two"],
  ["beta-one", "beta-three"],
  ["beta-two", "beta-four"],
  ["beta-three", "beta-five"],
];

export const PAGE_IDS = PAGES.map((p) => p.id);
export const summaryOf = (title: string) => `Synthetic summary of ${title}.`;

export const atlas: AtlasPayload = {
  nodes: PAGES.map((p) => ({ id: p.id, title: p.title, domain: p.domain, typeTag: p.tags[1], tags: p.tags })),
  links: LINKS.map(([a, b]) => [PAGE_IDS.indexOf(a), PAGE_IDS.indexOf(b)] as [number, number]),
  domains: ["alpha", "beta"],
};

/** The `graph_update` socket message: the full graph, wikilink edges only. */
export const graphUpdate = {
  type: "graph_update",
  data: {
    nodes: PAGES.map((p, i) => ({
      id: p.id,
      type: "wikiNode",
      position: { x: (i % 3) * 300, y: Math.floor(i / 3) * 200 },
      data: {
        title: p.title,
        tags: p.tags,
        domain: [p.domain],
        typeTag: p.tags[1],
        summary: summaryOf(p.title),
        updated: "2026-01-01",
        path: `${p.domain}/${p.id}.md`,
        dimmed: false,
      },
    })),
    edges: LINKS.map(([source, target]) => ({
      id: `${source}->${target}`,
      source,
      target,
      data: { edgeType: "wikilink" },
    })),
    domains: ["alpha", "beta"],
  },
};

export const sseFrames = (...events: Record<string, unknown>[]) =>
  events.map((e) => `data: ${JSON.stringify(e)}\n\n`).join("");
