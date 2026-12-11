import { describe, expect, it } from "vitest";
import { NEXT_PAGE_TARGETS, parseNextPage, setNextPagePrefill, takeClaimText, takeReportCategory, toReportCategory } from "@/lib/next-page";

describe("next_page", () => {
  it("maps each page to its screen and label", () => {
    expect(NEXT_PAGE_TARGETS.unit).toEqual({ to: "/unit", label: "helpActUnit" });
    expect(NEXT_PAGE_TARGETS.report).toEqual({ to: "/report", label: "helpActReport" });
    expect(NEXT_PAGE_TARGETS.rumours).toEqual({ to: "/rumours", label: "helpActRumour" });
    expect(NEXT_PAGE_TARGETS.track).toEqual({ to: "/receipts", label: "helpActTrack" });
    expect(NEXT_PAGE_TARGETS.ask).toEqual({ to: "/ask", label: "helpActAsk" });
  });
  it("shows nothing for null or unknown pages", () => {
    expect(parseNextPage(null)).toBeNull();
    expect(parseNextPage({ page: "home" })).toBeNull();
  });
  it("preselects the report category but never copies words into the description", () => {
    expect(toReportCategory("cat_queue_management")).toBe("queue_management");
    expect(toReportCategory("cat_made_up")).toBeNull();
    setNextPagePrefill({ page: "report", category: "cat_intimidation" }, "they are shouting");
    expect(takeClaimText()).toBeNull();
    expect(takeReportCategory()).toBe("intimidation");
    expect(takeReportCategory()).toBeNull();
  });
  it("puts the person's own words into the rumour box", () => {
    setNextPagePrefill({ page: "rumours", category: null }, " I heard voting moved ");
    expect(takeClaimText()).toBe("I heard voting moved");
  });
});
