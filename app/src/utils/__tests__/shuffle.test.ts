import { describe, expect, it } from "vitest";
import { shuffled } from "../shuffle";

describe("shuffled", () => {
  it("returns a copy with the same items and leaves the input alone", () => {
    const input = ["a", "b", "c", "d"];
    const out = shuffled(input);
    expect([...out].sort()).toEqual(input);
    expect(input).toEqual(["a", "b", "c", "d"]);
  });

  it("does not keep the file order every time", () => {
    const input = Array.from({ length: 8 }, (_, i) => i);
    const orders = new Set(Array.from({ length: 20 }, () => shuffled(input).join(",")));
    expect(orders.size).toBeGreaterThan(1);
  });
});
