import { afterEach, describe, expect, it, vi } from "vitest";
import { readFlag, writeFlag } from "../storedFlag";

afterEach(() => {
  vi.restoreAllMocks();
  localStorage.clear();
});

describe("storedFlag", () => {
  it("round-trips a flag and defaults to false", () => {
    expect(readFlag("k")).toBe(false);
    writeFlag("k", true);
    expect(localStorage.getItem("k")).toBe("1");
    expect(readFlag("k")).toBe(true);
    writeFlag("k", false);
    expect(readFlag("k")).toBe(false);
  });

  it("survives blocked storage", () => {
    vi.spyOn(Storage.prototype, "getItem").mockImplementation(() => {
      throw new Error("blocked");
    });
    vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => {
      throw new Error("blocked");
    });
    expect(readFlag("k")).toBe(false);
    expect(() => writeFlag("k", true)).not.toThrow();
  });
});
