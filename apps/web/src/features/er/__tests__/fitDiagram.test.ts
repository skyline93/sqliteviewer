import { describe, expect, it } from "vitest";
import { getFitViewOptions, getNodeCenter } from "@/features/er/fitDiagram";

describe("getFitViewOptions", () => {
  it("uses pixel padding for small graphs", () => {
    const opts = getFitViewOptions(5);
    expect(opts.padding).toEqual({ x: "56px", y: "40px" });
    expect(opts.minZoom).toBeUndefined();
    expect(opts.maxZoom).toBe(1);
  });

  it("uses looser pixel padding for large graphs", () => {
    const opts = getFitViewOptions(20);
    expect(opts.padding).toEqual({ x: "96px", y: "56px" });
    expect(opts.minZoom).toBeUndefined();
  });

  it("uses medium pixel padding for mid-size graphs", () => {
    const opts = getFitViewOptions(8);
    expect(opts.padding).toEqual({ x: "72px", y: "48px" });
    expect(opts.minZoom).toBeUndefined();
  });
});

describe("getNodeCenter", () => {
  it("returns the geometric center of a node", () => {
    expect(getNodeCenter({ x: 100, y: 200 }, 280, 160)).toEqual({
      x: 240,
      y: 280,
    });
  });
});
