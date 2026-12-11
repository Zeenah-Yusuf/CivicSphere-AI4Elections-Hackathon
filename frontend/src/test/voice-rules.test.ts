import { describe, expect, it } from "vitest";
import { ApiError } from "@/lib/api";
import { isSttDisabled } from "@/components/ask/AskScreen";

describe("voice availability", () => {
  it("recognises a 503 stt_disabled response", () => {
    const error = new ApiError("unavailable", 503, { detail: "stt_disabled" }, "Unavailable");
    expect(isSttDisabled(error)).toBe(true);
  });

  it("does not hide voice for an unrelated server error", () => {
    const error = new ApiError("server", 500, { detail: "temporary_failure" }, "Server error");
    expect(isSttDisabled(error)).toBe(false);
  });
});
