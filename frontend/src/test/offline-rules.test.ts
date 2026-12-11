import { describe, expect, it } from "vitest";
import { isPreviewHost, OFFLINE_SHELL_PATHS } from "@/lib/offline-rules";

describe("offline shell boundaries", () => {
  it("includes the report form and navigation but never APIs or OAuth pages", () => {
    expect(OFFLINE_SHELL_PATHS).toContain("/report");
    expect(OFFLINE_SHELL_PATHS).toContain("/demo");
    expect(OFFLINE_SHELL_PATHS.filter((path) => path.startsWith("/api") || path.startsWith("/~oauth"))).toEqual([]);
  });
  it("refuses main, numbered, workspace and development preview hosts", () => {
    for (const host of ["id-preview--project.lovable.app", "preview-2--project.lovable.app", "preview-workspace--project.gptengineer.run", "project--project-dev.lovable.app", "app.lovableproject.com", "app.lovableproject-dev.com", "beta.lovable.dev"]) {
      expect(isPreviewHost(host)).toBe(true);
    }
  });
  it("keeps published and custom-domain hosts eligible", () => {
    expect(isPreviewHost("civicsphere-ng.lovable.app")).toBe(false);
    expect(isPreviewHost("preview-v2--shop.example.com")).toBe(false);
  });
});