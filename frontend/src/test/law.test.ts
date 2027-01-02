import { describe, expect, it } from "vitest";
import { markMatched, pdfLink } from "@/lib/law";
import { translateUi } from "@/lib/ui-messages";

describe("look up the law", () => {
  const text = "(1) Any person shall not canvass.\n(2) No weapons.\n(3) Fine of N500,000.";
  it("marks only the paragraphs in the matched part", () => {
    const out = markMatched(text, "(2) No weapons. (3) Fine of N500,000.");
    expect(out.map((p) => p.matched)).toEqual([false, true, true]);
    expect(out.map((p) => p.text).join("\n")).toBe(text);
  });
  it("marks nothing when the matched part is empty", () => {
    expect(markMatched(text, "").every((p) => !p.matched)).toBe(true);
  });
  it("opens the PDF at the section's page", () => {
    expect(pdfLink("/downloads/Electoral-Act-2026.pdf", 62)).toBe("/downloads/Electoral-Act-2026.pdf#page=62");
    expect(pdfLink("/downloads/Electoral-Act-2026.pdf", null)).toBe("/downloads/Electoral-Act-2026.pdf");
  });
  it("has a label in every language, in English until a reviewed translation is added", () => {
    expect(translateUi("en", "lawOfficialText")).toBe("Official text, not an approved answer");
    for (const lang of ["en", "pcm", "ha", "yo", "ig"] as const) {
      for (const key of ["lawTitle", "lawOfficialText", "lawNone", "lawRefused", "moreLawDesc"] as const) {
        expect(translateUi(lang, key).length).toBeGreaterThan(0);
      }
    }
  });
});
