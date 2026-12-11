import { afterEach, describe, expect, it, vi } from "vitest";
import { api, setAdminKey } from "@/lib/api";
import { DEMO_UNIT_ID, findDemoReport, handleDemoReport, resolveDemoClaim } from "@/lib/demo-flow";
import type { QueueItem } from "@/lib/api-types";

const report: QueueItem = { id: 33, module: "observe", pu_id: "SIM-00001", receipt: "RCPT-DEMO", summary: "Queue", priority: 0.5, status: "open" };
afterEach(() => { vi.restoreAllMocks(); setAdminKey(null); });
describe("live demo review boundaries", () => {
  it("uses SIM-00001 and matches only the demo receipt in the mixed queue", () => {
    expect(DEMO_UNIT_ID).toBe("SIM-00001");
    expect(findDemoReport([{ ...report, id: 1, receipt: "RCPT-OTHER" }, report], "RCPT-DEMO")).toEqual(report);
    expect(findDemoReport([report], undefined)).toBeUndefined();
  });
  it("resolves the claim as confirmed without pretending to handle a report", async () => {
    const resolve = vi.spyOn(api, "resolveQueueItem").mockResolvedValue({});
    await resolveDemoClaim(12, "Demo reviewed.");
    expect(resolve).toHaveBeenCalledExactlyOnceWith(12, { decision: "confirmed", note: "Demo reviewed." });
  });
  it("requires a note before separately marking the demo report handled", async () => {
    const resolve = vi.spyOn(api, "resolveQueueItem").mockResolvedValue({});
    await expect(handleDemoReport(report, "RCPT-DEMO", " ")).rejects.toThrow();
    expect(resolve).not.toHaveBeenCalled();
    await handleDemoReport(report, "RCPT-DEMO", " Reviewed safely. ");
    expect(resolve).toHaveBeenCalledExactlyOnceWith(33, { decision: "confirmed", note: "Reviewed safely." });
  });
  it("never resolves a different receipt, place or module", async () => {
    const resolve = vi.spyOn(api, "resolveQueueItem").mockResolvedValue({});
    for (const item of [{ ...report, receipt: "RCPT-OTHER" }, { ...report, pu_id: "SIM-00002" }, { ...report, module: "claim" as const }]) {
      await expect(handleDemoReport(item, "RCPT-DEMO", "Reviewed.")).rejects.toThrow();
    }
    expect(resolve).not.toHaveBeenCalled();
  });
});