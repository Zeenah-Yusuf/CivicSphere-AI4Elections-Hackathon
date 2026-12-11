import { describe, expect, it } from "vitest";
import { matchOption } from "@/lib/help-match";

const opts = ["Kano", "Kano Municipal", "Ọyọ", "Check my polling unit", "Ask a question"];
describe("help speech matching", () => {
  it("ignores case, accents and punctuation", () => expect(matchOption("oyo!", opts)).toBe("Ọyọ"));
  it("matches an option inside a sentence", () => expect(matchOption("I want to ask a question please", opts)).toBe("Ask a question"));
  it("returns null with no clear match", () => expect(matchOption("something else", opts)).toBeNull());
  it("returns null for an empty transcript", () => expect(matchOption("  ", opts)).toBeNull());
  it("returns null when two unrelated options are said", () => expect(matchOption("ask a question or check my polling unit", opts)).toBeNull());
});
