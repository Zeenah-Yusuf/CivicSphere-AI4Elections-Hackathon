import { describe, expect, it } from "vitest";
import { translate } from "@/lib/i18n";

describe("Easy mode wording", () => {
  it("uses a shorter Ask heading", () => {
    expect(translate("en", "askTitle", true)).toBe("Ask about voting");
  });

  it("uses plain wording for saving a report", () => {
    expect(translate("en", "reportTitle", true)).toBe("Tell us what happened");
  });

  it("keeps the standard wording when Easy mode is off", () => {
    expect(translate("en", "askTitle", false)).toBe("Ask a voting question");
  });

  it("uses the reviewed translation in Easy mode for other languages", () => {
    expect(translate("ha", "askTitle", true)).toBe("Yi tambaya game da zaɓe");
  });

  it("preserves the exact Hausa footer wording", () => {
    expect(translate("ha", "builtBy")).toBe("Waɗanda suka gina");
  });

  it("preserves the exact Hausa report field wording", () => {
    expect(translate("ha", "descriptionLabel")).toBe("Taƙaitaccen bayani");
  });

  it("uses the stronger report privacy hint in standard and Easy mode", () => {
    const hint = "Describe what you saw at the place. Do not include names, phone numbers, or anyone's health or disability details.";
    expect(translate("en", "descriptionHint")).toBe(hint);
    expect(translate("en", "descriptionHint", true)).toBe(hint);
  });
});
