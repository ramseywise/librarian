import { describe, expect, it } from "vitest";
import { graphPayloadSchema, wikiNodeDataSchema } from "../../schemas/graph";
import payload from "./fixtures/wiki-payload.json";

// The fixture is parse_wiki() output, written by tests/api/test_wiki_parser.py. Node data is
// strict: a key the server adds or renames fails here until the schema names it.
describe("wiki payload against the strict node schema", () => {
  it("parses the server fixture", () => {
    expect(graphPayloadSchema.safeParse(payload).success).toBe(true);
  });

  it("rejects a node whose typeTag was renamed", () => {
    const { typeTag, ...rest } = payload.nodes[0].data;
    const renamed = { ...rest, type_tag: typeTag };
    expect(wikiNodeDataSchema.safeParse(renamed).success).toBe(false);
  });
});
