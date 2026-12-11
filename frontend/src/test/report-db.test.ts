import { IDBFactory } from "fake-indexeddb";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

describe("bounded report database connections", () => {
  beforeEach(() => { vi.resetModules(); vi.stubGlobal("indexedDB", new IDBFactory()); });
  afterEach(() => { vi.useRealTimers(); vi.unstubAllGlobals(); });

  it("rejects a nonresponding open after exactly 5 seconds and permits a retry", async () => {
    vi.useFakeTimers();
    vi.stubGlobal("indexedDB", { open: () => ({}) });
    const { reportDatabase } = await import("@/lib/report-db");
    let settled = false;
    const opening = reportDatabase().catch((error: unknown) => { settled = true; return error; });
    await vi.advanceTimersByTimeAsync(4_999);
    expect(settled).toBe(false);
    await vi.advanceTimersByTimeAsync(1);
    expect(await opening).toBeInstanceOf(Error);
    expect(settled).toBe(true);
    vi.useRealTimers();
    vi.stubGlobal("indexedDB", new IDBFactory());
    const database = await reportDatabase();
    expect(database.version).toBe(2);
    database.close();
  });

  it("rejects an upgrade blocked by a legacy second tab rather than hanging", async () => {
    const legacy = await new Promise<IDBDatabase>((resolve, reject) => {
      const request = indexedDB.open("civicsphere", 1);
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
    });
    const { reportDatabase } = await import("@/lib/report-db");
    await expect(reportDatabase()).rejects.toThrow("blocked by another tab");
    legacy.close();
  });

  it("closes the existing connection on versionchange so another tab can upgrade", async () => {
    const { reportDatabase } = await import("@/lib/report-db");
    const first = await reportDatabase();
    const close = vi.spyOn(first, "close");
    const upgraded = await new Promise<IDBDatabase>((resolve, reject) => {
      const request = indexedDB.open("civicsphere", 3);
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
      request.onblocked = () => reject(new Error("First connection did not close"));
    });
    expect(close).toHaveBeenCalledOnce();
    expect(upgraded.version).toBe(3);
    upgraded.close();
  });
});