import { IDBFactory } from "fake-indexeddb";
import { Blob as NodeBlob } from "node:buffer";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const input = { pu_id: "SIM-00001", category: "queue_management" as const, description: "Long queue", has_photo_evidence: false };
const response = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });

describe("offline report storage and deletion", () => {
  beforeEach(() => {
    vi.resetModules();
    localStorage.clear();
    vi.stubGlobal("indexedDB", new IDBFactory());
    Object.defineProperty(navigator, "onLine", { configurable: true, value: false });
  });
  afterEach(() => { vi.useRealTimers(); vi.unstubAllGlobals(); });

  it("persists a UUID operation before any network call and keeps it offline", async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    const queue = await import("@/lib/report-queue");
    const op = await queue.enqueueReport(input);
    await queue.syncNow();
    expect(op.operation_id).toMatch(/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i);
    expect(await queue.listOps()).toEqual([op]);
    expect(fetchMock).not.toHaveBeenCalled();
    vi.resetModules();
    const reopened = await import("@/lib/report-queue");
    expect(await reopened.listOps()).toEqual([op]);
  });

  it("reports inaccessible device storage and lets a later retry recover", async () => {
    vi.stubGlobal("indexedDB", { open: () => { throw new Error("Storage unavailable"); } });
    const queue = await import("@/lib/report-queue");
    await queue.loadSavedReports();
    expect(queue.getQueueSnapshot()).toMatchObject({ ready: true, storageError: true });
    vi.stubGlobal("indexedDB", new IDBFactory());
    await queue.loadSavedReports();
    expect(queue.getQueueSnapshot()).toMatchObject({ ready: true, storageError: false, ops: [], receipts: [] });
  });

  it("ends saved-report loading after 5 seconds when the database never answers", async () => {
    vi.stubGlobal("indexedDB", { open: () => ({}) });
    const queue = await import("@/lib/report-queue");
    vi.useFakeTimers();
    const loading = queue.loadSavedReports();
    await vi.advanceTimersByTimeAsync(4_999);
    expect(queue.getQueueSnapshot().ready).toBe(false);
    await vi.advanceTimersByTimeAsync(1);
    await loading;
    expect(queue.getQueueSnapshot()).toMatchObject({ ready: true, storageError: true, syncing: false });
  });

  it("sends saved operations with a persistent client ID and stores both codes", async () => {
    const queue = await import("@/lib/report-queue");
    const op = await queue.enqueueReport(input);
    await queue.syncNow();
    const fetchMock = vi.fn(async (_url: RequestInfo | URL, init?: RequestInit) => {
      expect(await queue.listOps()).toEqual([op]);
      const body = JSON.parse(String(init?.body));
      expect(body.operations[0].operation_id).toBe(op.operation_id);
      expect(body.operations[0]).not.toHaveProperty("state");
      expect(body.client_id).toBe(queue.getClientId());
      return response({ accepted: [op.operation_id], duplicates: [], rejected: [], receipts: { [op.operation_id]: "RCPT-123" }, delete_codes: { [op.operation_id]: "DEL-1234" } });
    });
    vi.stubGlobal("fetch", fetchMock);
    Object.defineProperty(navigator, "onLine", { configurable: true, value: true });
    await queue.syncNow();
    expect(await queue.listOps()).toEqual([]);
    expect(await queue.listReceipts()).toEqual([expect.objectContaining({ receipt: "RCPT-123", delete_code: "DEL-1234" })]);
    const id = queue.getClientId();
    vi.resetModules();
    const reopened = await import("@/lib/report-queue");
    expect(reopened.getClientId()).toBe(id);
    expect((await reopened.listReceipts())[0]?.delete_code).toBe("DEL-1234");
  });

  it("retains pending reports when the network fails", async () => {
    const queue = await import("@/lib/report-queue");
    const op = await queue.enqueueReport(input);
    await queue.syncNow();
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("offline")));
    Object.defineProperty(navigator, "onLine", { configurable: true, value: true });
    await queue.syncNow();
    expect(await queue.listOps()).toEqual([op]);
  });

  it("sends both codes to the deletion endpoint and only marks deleted on success", async () => {
    const queue = await import("@/lib/report-queue");
    const receipt = { receipt: "RCPT-123", delete_code: "DEL-1234", operation_id: "a", category: input.category, pu_id: input.pu_id, created_at: "2026-12-08T19:27:00Z" };
    const fetchMock = vi.fn<(input: RequestInfo | URL, init?: RequestInit) => Promise<Response>>().mockResolvedValue(response({ status: "deleted" }));
    vi.stubGlobal("fetch", fetchMock);
    await queue.deleteStoredReport(receipt, receipt.delete_code);
    const call = fetchMock.mock.calls[0];
    expect(String(call?.[0])).toContain("/v1/report/delete");
    expect(call?.[1]).toMatchObject({ method: "POST", body: JSON.stringify({ receipt: "RCPT-123", delete_code: "DEL-1234" }) });
    expect((await queue.listReceipts())[0]).toMatchObject({ ...receipt, deleted: true });
    fetchMock.mockResolvedValue(response({ detail: "wrong code" }, 403));
    await expect(queue.deleteStoredReport({ ...receipt, receipt: "RCPT-456" }, receipt.delete_code)).rejects.toThrow();
    expect((await queue.listReceipts()).some((r) => r.receipt === "RCPT-456")).toBe(false);
  });

  it("removes a receipt with no saved delete code only from this device, durably and without a server call", async () => {
    const queue = await import("@/lib/report-queue");
    const { reportTransaction } = await import("@/lib/report-db");
    const receipt = { receipt: "RCPT-LOCAL", operation_id: "local", category: input.category, pu_id: input.pu_id, created_at: "2026-12-10T12:00:00Z" };
    await reportTransaction(["receipts"], "readwrite", (t) => t.objectStore("receipts").put(receipt));
    await queue.loadSavedReports();
    expect(queue.getQueueSnapshot().receipts).toEqual([receipt]);
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    await queue.removeReceiptFromDevice(receipt);
    expect(queue.getQueueSnapshot().receipts).toEqual([]);
    expect(await queue.listReceipts()).toEqual([]);
    expect(fetchMock).not.toHaveBeenCalled();
    vi.resetModules();
    const reopened = await import("@/lib/report-queue");
    expect(await reopened.listReceipts()).toEqual([]);
  });

  it("sends online when storage fails and exposes both codes without persistence", async () => {
    vi.stubGlobal("indexedDB", { open: () => { throw new Error("Storage unavailable"); } });
    Object.defineProperty(navigator, "onLine", { configurable: true, value: true });
    vi.stubGlobal("fetch", vi.fn(async (_url: unknown, init?: RequestInit) => {
      const body = JSON.parse(String(init?.body));
      const id = body.operations[0].operation_id;
      return response({ accepted: [id], receipts: { [id]: "RCPT-FALLBACK" }, delete_codes: { [id]: "DEL-FALLBACK" } });
    }));
    const queue = await import("@/lib/report-queue");
    await queue.enqueueReport(input);
    expect(queue.getQueueSnapshot()).toMatchObject({ ready: true, syncing: false, storageError: true, ops: [], receipts: [expect.objectContaining({ receipt: "RCPT-FALLBACK", delete_code: "DEL-FALLBACK" })] });
  });

  it("fails clearly offline when storage cannot save instead of hanging", async () => {
    vi.stubGlobal("indexedDB", { open: () => { throw new Error("Storage unavailable"); } });
    const queue = await import("@/lib/report-queue");
    await expect(queue.enqueueReport(input, [new Blob(["photo"])] )).rejects.toThrow("Cannot save an offline report");
    expect(queue.getQueueSnapshot()).toMatchObject({ ready: true, syncing: false, storageError: true });
  });

  it("stores a photo Blob separately offline and publishes the receipt before a slow upload", async () => {
    vi.stubGlobal("Blob", NodeBlob); // Node structuredClone supports native Blobs, not jsdom's wrapper.
    const queue = await import("@/lib/report-queue");
    const photo = new Blob(["test-photo"], { type: "image/jpeg" });
    const op = await queue.enqueueReport({ ...input, has_photo_evidence: true }, [photo]);
    await queue.syncNow();
    const { reportTransaction } = await import("@/lib/report-db");
    const stored = await reportTransaction(["photos"], "readonly", (t) => t.objectStore("photos").getAll());
    expect(stored?.[0]?.blob).toBeInstanceOf(Blob);
    expect(await stored?.[0]?.blob.text()).toBe("test-photo");
    expect(await queue.listOps()).toEqual([op]);
    expect(op).not.toHaveProperty("photos");
    const { api } = await import("@/lib/api");
    let releasePhoto: ((value: Awaited<ReturnType<typeof api.reportPhoto>>) => void) | undefined;
    const upload = vi.spyOn(api, "reportPhoto").mockImplementation(() => new Promise((resolve) => { releasePhoto = resolve; }));
    const fetchMock = vi.fn(async () => {
      return response({ accepted: [op.operation_id], receipts: { [op.operation_id]: "RCPT-PHOTO" }, delete_codes: { [op.operation_id]: "DEL-PHOTO" } });
    });
    vi.stubGlobal("fetch", fetchMock);
    Object.defineProperty(navigator, "onLine", { configurable: true, value: true });
    await queue.syncNow();
    await vi.waitFor(() => expect(releasePhoto).toBeDefined());
    expect(queue.getQueueSnapshot()).toMatchObject({ syncing: false, ops: [], receipts: [expect.objectContaining({ receipt: "RCPT-PHOTO", delete_code: "DEL-PHOTO" })] });
    releasePhoto?.({ status: "stored", photo_id: "photo-1", photos: 1, max_photos: 3 });
    await vi.waitFor(() => expect(queue.getQueueSnapshot().photosWaiting).toBe(0));
    expect(queue.getQueueSnapshot().photoResults[0]?.message).toBe("photoAdded");
    expect(upload).toHaveBeenCalledWith("RCPT-PHOTO", "DEL-PHOTO", photo);
    upload.mockRestore();
  });

  it("keeps the accepted report and reports each failed photo separately", async () => {
    const queue = await import("@/lib/report-queue");
    const op = await queue.enqueueReport({ ...input, has_photo_evidence: true }, [new Blob(["photo"])]);
    await queue.syncNow();
    vi.stubGlobal("fetch", vi.fn(async (url: unknown) => String(url).endsWith("/report/photo") ? response({ detail: "not_an_image" }, 422) : response({ accepted: [op.operation_id], receipts: { [op.operation_id]: "RCPT-FAIL" }, delete_codes: { [op.operation_id]: "DEL-FAIL" } })));
    Object.defineProperty(navigator, "onLine", { configurable: true, value: true });
    await queue.syncNow();
    await vi.waitFor(() => expect(queue.getQueueSnapshot().photoResults[0]?.message).toBe("photoFailed"));
    expect(queue.getQueueSnapshot()).toMatchObject({ syncing: false, ops: [], receipts: [expect.objectContaining({ receipt: "RCPT-FAIL", delete_code: "DEL-FAIL" })] });
  });
  it("times out a stuck photo without keeping the report spinner active", async () => {
    const queue = await import("@/lib/report-queue");
    const op = await queue.enqueueReport({ ...input, has_photo_evidence: true }, [new Blob(["photo"])]);
    await queue.syncNow();
    const { api } = await import("@/lib/api");
    const upload = vi.spyOn(api, "reportPhoto").mockImplementation(() => new Promise(() => {}));
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(response({ accepted: [op.operation_id], receipts: { [op.operation_id]: "RCPT-TIMEOUT" }, delete_codes: { [op.operation_id]: "DEL-TIMEOUT" } })));
    Object.defineProperty(navigator, "onLine", { configurable: true, value: true });
    vi.useFakeTimers({ toFake: ["setTimeout", "clearTimeout"] });
    await queue.syncNow();
    await vi.waitFor(() => expect(upload).toHaveBeenCalled());
    expect(queue.getQueueSnapshot().syncing).toBe(false);
    await vi.advanceTimersByTimeAsync(15_000);
    await vi.waitFor(() => expect(queue.getQueueSnapshot().photoResults[0]?.message).toBe("photoFailed"));
    expect(queue.getQueueSnapshot().receipts[0]?.receipt).toBe("RCPT-TIMEOUT");
    upload.mockRestore();
  });
});