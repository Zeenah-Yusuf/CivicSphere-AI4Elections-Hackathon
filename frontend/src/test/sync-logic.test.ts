import { describe, expect, it } from "vitest";
import { applySyncResult, type QueuedOp } from "@/lib/sync-logic";

const op = (id: string): QueuedOp => ({
  operation_id: id, pu_id: "SIM-00001", category: "queue_management", description: "x",
  severity_hint: null, has_photo_evidence: false, client_timestamp: "2030-01-15T07:00:00Z", state: "pending",
});

describe("applySyncResult", () => {
  it("removes operations that come back accepted", () => {
    const out = applySyncResult([op("a"), op("b")], { accepted: ["a"], duplicates: [], rejected: [], receipts: {} });
    expect(out.remove).toEqual(["a"]);
  });
  it("removes operations that come back as duplicates", () => {
    const out = applySyncResult([op("a")], { accepted: [], duplicates: ["a"], rejected: [], receipts: {} });
    expect(out.remove).toEqual(["a"]);
  });
  it("keeps operations the server did not mention (never lose data)", () => {
    const out = applySyncResult([op("a"), op("b")], { accepted: ["a"], duplicates: [], rejected: [], receipts: {} });
    expect(out.remove).not.toContain("b");
  });
  it("keeps rejected operations instead of removing them", () => {
    const out = applySyncResult([op("a")], { accepted: [], duplicates: [], rejected: [{ operation_id: "a", reason: "bad_unit" }], receipts: {} });
    expect(out.remove).toEqual([]);
    expect(out.rejected).toEqual([{ operation_id: "a", reason: "bad_unit" }]);
  });
  it("stores the returned receipts", () => {
    const out = applySyncResult([op("a")], { accepted: ["a"], duplicates: [], rejected: [], receipts: { a: "RCPT-1" } });
    expect(out.receipts).toEqual([{ operation_id: "a", receipt: "RCPT-1" }]);
  });
  it("stores delete codes alongside receipt numbers", () => {
    const out = applySyncResult([op("a")], { accepted: ["a"], duplicates: [], rejected: [], receipts: { a: "RCPT-1" }, delete_codes: { a: "DEL-1234" } });
    expect(out.receipts).toEqual([{ operation_id: "a", receipt: "RCPT-1", delete_code: "DEL-1234" }]);
  });
  it("supports receipt objects containing a delete code", () => {
    const out = applySyncResult([op("a")], { accepted: ["a"], duplicates: [], rejected: [], receipts: { a: { receipt: "RCPT-1", delete_code: "DEL-1234" } } });
    expect(out.receipts).toEqual([{ operation_id: "a", receipt: "RCPT-1", delete_code: "DEL-1234" }]);
  });
  it("does not store receipts for operations that were not sent", () => {
    expect(applySyncResult([op("a")], { accepted: [], duplicates: [], rejected: [], receipts: { unknown: "RCPT-2" } }).receipts).toEqual([]);
  });
  it("never deletes a rejected operation even in a contradictory response", () => {
    expect(applySyncResult([op("a")], { accepted: ["a"], duplicates: [], rejected: [{ operation_id: "a", reason: "bad_unit" }], receipts: {} }).remove).toEqual([]);
  });
});
