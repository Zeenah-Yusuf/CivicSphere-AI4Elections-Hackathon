import { describe, expect, it } from "vitest";
import { ApiError } from "@/lib/api";
import { fitSize, photoErrorKey } from "@/lib/photo";
import { translateUi } from "@/lib/ui-messages";

describe("photo evidence", () => {
  it("limits the long side to 1600px and never enlarges", () => {
    expect(fitSize(4000, 3000)).toEqual({ width: 1600, height: 1200 });
    expect(fitSize(1000, 3200)).toEqual({ width: 500, height: 1600 });
    expect(fitSize(800, 600)).toEqual({ width: 800, height: 600 });
  });
  it("maps upload errors to the agreed messages", () => {
    expect(photoErrorKey(new ApiError("server", 413, null, ""))).toBe("photoTooLarge");
    expect(photoErrorKey(new ApiError("validation", 422, null, ""))).toBe("photoFailed");
    expect(photoErrorKey(new ApiError("server", 409, null, ""))).toBe("photoLimit");
    expect(photoErrorKey(new ApiError("network", null, null, ""))).toBeNull();
  });
  it("shows the reviewed wording per language", () => {
    expect(translateUi("ha", "photoAdd")).toBe("Ƙara hoto (ba dole ba)");
    expect(translateUi("yo", "photoLimit")).toBe("Tó fọ́tò mẹ́ta.");
    expect(translateUi("en", "photoHint")).toMatch(/^Do not photograph faces/);
  });
});
