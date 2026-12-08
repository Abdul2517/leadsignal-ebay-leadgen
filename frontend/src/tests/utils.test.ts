import { describe, expect, it } from "vitest";

import { cn, gradeColor } from "@/lib/utils";

describe("cn", () => {
  it("merges class names and resolves tailwind conflicts", () => {
    expect(cn("px-2", "px-4")).toBe("px-4");
    expect(cn("text-sm", undefined, "font-bold")).toBe("text-sm font-bold");
  });
});

describe("gradeColor", () => {
  it("returns a distinct class string for each grade", () => {
    const grades = ["A", "B", "C", "D", "F"];
    const results = grades.map(gradeColor);
    expect(new Set(results).size).toBe(grades.length);
  });
});
