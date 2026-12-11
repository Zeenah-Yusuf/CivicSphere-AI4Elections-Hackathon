// Offline-first reporting with bounded storage and independent evidence uploads.
import { ApiError, api } from "./api";
import { requestHaptic } from "./haptics";
import type { ReportCategory } from "./api-types";
import { photoErrorKey } from "./photo";
import type { PhotoMessageKey } from "./ui-messages";
import { reportTransaction } from "./report-db";
import { applySyncResult, MAX_BATCH, type QueuedOp } from "./sync-logic";

export type { QueuedOp };
export interface StoredReceipt { receipt: string; operation_id: string; category: ReportCategory; pu_id: string; created_at: string; delete_code?: string; deleted?: boolean }
export interface StoredPhoto { id: string; operation_id: string; receipt?: string; blob: Blob; failed?: boolean }
export interface PhotoResult { id: string; receipt: string; message: PhotoMessageKey }
const OPS = "ops", RECEIPTS = "receipts", PHOTOS = "photos";
const CLIENT_KEY = "civicsphere.client_id";
// Session fallback only: never serialize Blobs or report text to localStorage.
const memoryOps = new Map<string, QueuedOp>();
const memoryReceipts = new Map<string, StoredReceipt>();
const memoryPhotos = new Map<string, StoredPhoto>();
const removedOps = new Set<string>();
const removedPhotos = new Set<string>();
const removedReceipts = new Set<string>();
let storageUnavailable = false;
let sessionClientId: string | null = null;

async function tx<T>(store: string, mode: IDBTransactionMode, fn: (s: IDBObjectStore) => IDBRequest<T> | void) {
  if (storageUnavailable) throw new Error("Device storage unavailable");
  try { return await reportTransaction([store], mode, (t) => fn(t.objectStore(store))); }
  catch (error) { storageUnavailable = true; throw error; }
}
export async function listOps() {
  const stored = (await tx<QueuedOp[]>(OPS, "readonly", (s) => s.getAll())) ?? [];
  return [...new Map([...stored, ...memoryOps.values()].map((o) => [o.operation_id, o])).values()]
    .filter((o) => !removedOps.has(o.operation_id)).sort((a, b) => a.client_timestamp.localeCompare(b.client_timestamp));
}
export async function listReceipts() {
  const stored = (await tx<StoredReceipt[]>(RECEIPTS, "readonly", (s) => s.getAll())) ?? [];
  return [...new Map([...stored, ...memoryReceipts.values()].map((r) => [r.receipt, r])).values()]
    .filter((r) => !removedReceipts.has(r.receipt))
    .sort((a, b) => b.created_at.localeCompare(a.created_at));
}
async function listPhotos() {
  const stored = (await tx<StoredPhoto[]>(PHOTOS, "readonly", (s) => s.getAll())) ?? [];
  return [...new Map([...stored, ...memoryPhotos.values()].map((p) => [p.id, p])).values()].filter((p) => !removedPhotos.has(p.id));
}

export function getClientId(): string {
  try {
    const stored = localStorage.getItem(CLIENT_KEY);
    sessionClientId = stored ?? sessionClientId ?? crypto.randomUUID();
    if (!stored) localStorage.setItem(CLIENT_KEY, sessionClientId);
  } catch { sessionClientId ??= crypto.randomUUID(); }
  return sessionClientId;
}

export interface QueueSnapshot { photosWaiting: number; photoMessage: PhotoMessageKey | null; photoResults: PhotoResult[]; ops: QueuedOp[]; receipts: StoredReceipt[]; syncing: boolean; lastError: boolean; ready: boolean; storageError: boolean }
let snapshot: QueueSnapshot = { photosWaiting: 0, photoMessage: null, photoResults: [], ops: [], receipts: [], syncing: false, lastError: false, ready: false, storageError: false };
const subs = new Set<() => void>();
export const subscribeQueue = (fn: () => void) => (subs.add(fn), () => void subs.delete(fn));
export const getQueueSnapshot = () => snapshot;
const SERVER_SNAPSHOT: QueueSnapshot = snapshot;
export const getServerSnapshot = () => SERVER_SNAPSHOT;
function setFlags(patch: Partial<QueueSnapshot>) {
  snapshot = { ...snapshot, ...patch };
  subs.forEach((f) => f());
}
async function refresh(patch: Partial<QueueSnapshot> = {}) {
  try {
    const [ops, receipts, photos] = await Promise.all([listOps(), listReceipts(), listPhotos()]);
    for (const op of ops) memoryOps.set(op.operation_id, op);
    for (const receipt of receipts) memoryReceipts.set(receipt.receipt, receipt);
    for (const photo of photos) memoryPhotos.set(photo.id, photo);
    setFlags({ ...patch, ops, receipts, photosWaiting: photos.filter((p) => !p.failed).length, ready: true, storageError: false });
  } catch {
    setFlags({ ...patch, ops: [...memoryOps.values()], receipts: [...memoryReceipts.values()].sort((a, b) => b.created_at.localeCompare(a.created_at)), photosWaiting: [...memoryPhotos.values()].filter((p) => !p.failed).length, ready: true, storageError: true });
  }
}
export async function loadSavedReports() { storageUnavailable = false; await refresh(); }

function deadline<T>(work: Promise<T>, ms: number): Promise<T> {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error("Request timed out")), ms);
    work.then((value) => { clearTimeout(timer); resolve(value); }, (error: unknown) => { clearTimeout(timer); reject(error); });
  });
}

export async function enqueueReport(input: { pu_id: string; category: ReportCategory; description: string; has_photo_evidence: boolean }, photos: Blob[] = []) {
  const op: QueuedOp = { operation_id: crypto.randomUUID(), ...input, severity_hint: null, client_timestamp: new Date().toISOString(), state: "pending" };
  const evidence = photos.map((blob): StoredPhoto => ({ id: crypto.randomUUID(), operation_id: op.operation_id, blob }));
  let persisted = false;
  try {
    if (storageUnavailable) throw new Error("Device storage unavailable");
    await reportTransaction([OPS, PHOTOS], "readwrite", (t) => {
      t.objectStore(OPS).put(op);
      for (const photo of evidence) t.objectStore(PHOTOS).put(photo);
    });
    persisted = true;
  } catch {
    storageUnavailable = true;
    setFlags({ ready: true, storageError: true });
    // Without durable storage an offline form must remain intact, not claim it was saved.
    if (!navigator.onLine) throw new Error("Cannot save an offline report on this device");
  }
  memoryOps.set(op.operation_id, op);
  for (const photo of evidence) memoryPhotos.set(photo.id, photo);
  await refresh();
  if (persisted) void syncNow().then(() => {
    // An app-open/offline sync may have been finishing when this report was saved.
    if (navigator.onLine && memoryOps.get(op.operation_id)?.state === "pending" && !snapshot.lastError) void syncNow();
  });
  else {
    await syncNow();
    if (![...memoryReceipts.values()].some((r) => r.operation_id === op.operation_id)) throw new Error("Report was not accepted; retry sending");
  }
  return op;
}

async function deletePhotosWhere(match: (p: StoredPhoto) => boolean) {
  const photos = storageUnavailable ? [...memoryPhotos.values()] : await listPhotos();
  const removed = photos.filter(match);
  for (const p of removed) { memoryPhotos.delete(p.id); removedPhotos.add(p.id); }
  if (!storageUnavailable) await tx(PHOTOS, "readwrite", (s) => { for (const p of removed) s.delete(p.id); });
}
export async function discardOp(id: string) {
  await tx(OPS, "readwrite", (s) => s.delete(id));
  memoryOps.delete(id); removedOps.add(id);
  await deletePhotosWhere((p) => p.operation_id === id);
  await refresh();
}
export async function removeReceiptFromDevice(receipt: StoredReceipt) {
  // Device-only removal never contacts the API or claims the report was deleted.
  await tx(RECEIPTS, "readwrite", (s) => s.delete(receipt.receipt));
  memoryReceipts.delete(receipt.receipt);
  removedReceipts.add(receipt.receipt);
  await refresh();
}
export async function deleteStoredReport(receipt: StoredReceipt, deleteCode: string) {
  if (!deleteCode.trim()) throw new Error("Delete code required");
  const result = await deadline(api.deleteReport({ receipt: receipt.receipt, delete_code: deleteCode.trim() }), 15_000);
  if (result?.deleted === false || (result?.status && !["deleted", "already_deleted", "ok", "success"].includes(result.status))) throw new Error("Report deletion was not confirmed");
  const deleted = { ...receipt, delete_code: deleteCode.trim(), deleted: true };
  memoryReceipts.set(receipt.receipt, deleted);
  try { await tx(RECEIPTS, "readwrite", (s) => s.put(deleted)); } catch { /* retain successful deletion in this session */ }
  await deletePhotosWhere((p) => p.receipt === receipt.receipt || p.operation_id === receipt.operation_id);
  await refresh();
  requestHaptic("success");
}

let inFlight: Promise<void> | null = null;
export function syncNow(): Promise<void> {
  inFlight ??= doSync().catch(() => setFlags({ lastError: true, ready: true })).finally(() => { setFlags({ syncing: false }); inFlight = null; });
  return inFlight;
}
async function doSync() {
  await refresh();
  if (!navigator.onLine) return;
  setFlags({ syncing: true });
  try {
    // Include work enqueued while another batch is in flight.
    while (snapshot.ops.some((o) => o.state === "pending")) {
      const batch = snapshot.ops.filter((o) => o.state === "pending").slice(0, MAX_BATCH);
      const operations = batch.map(({ state: _s, reject_reason: _r, ...op }) => op);
      const res = await deadline(api.sync({ client_id: getClientId(), operations }), 15_000);
      const out = applySyncResult(batch, res);
      const byId = new Map(batch.map((o) => [o.operation_id, o]));
      // Publish both credentials before disk writes or photo requests can delay them.
      for (const r of out.receipts) {
        const o = byId.get(r.operation_id);
        memoryReceipts.set(r.receipt, { ...memoryReceipts.get(r.receipt), ...r, category: o?.category ?? "information_gap", pu_id: o?.pu_id ?? "", created_at: new Date().toISOString() });
      }
      for (const id of out.remove) { memoryOps.delete(id); removedOps.add(id); }
      for (const r of out.rejected) {
        const o = byId.get(r.operation_id);
        if (o) memoryOps.set(r.operation_id, { ...o, state: "rejected", reject_reason: r.reason });
      }
      setFlags({ receipts: [...memoryReceipts.values(), ...snapshot.receipts.filter((r) => !memoryReceipts.has(r.receipt))], ops: snapshot.ops.filter((o) => !out.remove.includes(o.operation_id)).map((o) => memoryOps.get(o.operation_id) ?? o), lastError: false });
      if (out.receipts.length) requestHaptic("receipt");
      try {
        if (storageUnavailable) throw new Error("Device storage unavailable");
        await reportTransaction([OPS, RECEIPTS, PHOTOS], "readwrite", (t) => {
          const rec = t.objectStore(RECEIPTS), ops = t.objectStore(OPS), photos = t.objectStore(PHOTOS);
          for (const r of out.receipts) {
            const receipt = memoryReceipts.get(r.receipt);
            if (receipt) rec.put(receipt);
          }
          for (const id of out.remove) ops.delete(id);
          for (const r of out.rejected) { const o = memoryOps.get(r.operation_id); if (o) ops.put(o); }
          const all = photos.getAll();
          all.onsuccess = () => {
            for (const p of all.result as StoredPhoto[]) {
              const r = out.receipts.find((x) => x.operation_id === p.operation_id);
              if (r) photos.put({ ...p, receipt: r.receipt });
            }
          };
        });
      } catch { storageUnavailable = true; }
      for (const p of memoryPhotos.values()) {
        const r = out.receipts.find((x) => x.operation_id === p.operation_id);
        if (r) memoryPhotos.set(p.id, { ...p, receipt: r.receipt });
      }
      await refresh({ lastError: false });
      // An incomplete server response must not spin/repeat forever.
      if (!out.remove.length && !out.rejected.length) throw new Error("Report acceptance was not confirmed");
    }
  } catch (error) {
    if (!(error instanceof ApiError)) requestHaptic("error");
    setFlags({ lastError: true });
  } finally { setFlags({ syncing: false }); }
  // Never include photo requests in the report's in-flight promise.
  void uploadPhotos().catch(() => setFlags({ photoMessage: "photoFailed" }));
}

let photosInFlight = false;
async function uploadPhotos() {
  if (photosInFlight || !navigator.onLine) return;
  photosInFlight = true;
  try {
    const photos = storageUnavailable ? [...memoryPhotos.values()] : await listPhotos();
    const receipts = new Map(snapshot.receipts.map((r) => [r.receipt, r]));
    await Promise.all(photos.filter((p) => p.receipt && !p.failed).map(async (p) => {
      const rec = p.receipt ? receipts.get(p.receipt) : undefined;
      if (!rec?.delete_code || rec.deleted) return;
      let message: PhotoMessageKey = "photoAdded";
      try {
        await deadline(api.reportPhoto(rec.receipt, rec.delete_code, p.blob), 15_000);
        memoryPhotos.delete(p.id); removedPhotos.add(p.id);
        if (!storageUnavailable) await tx(PHOTOS, "readwrite", (s) => s.delete(p.id));
      } catch (error) {
        message = photoErrorKey(error) ?? "photoFailed";
        const failed = { ...p, failed: true };
        memoryPhotos.set(p.id, failed);
        try { await tx(PHOTOS, "readwrite", (s) => s.put(failed)); } catch { /* keep Blob in session */ }
      }
      setFlags({ photoMessage: message, photoResults: [...snapshot.photoResults.filter((r) => r.id !== p.id), { id: p.id, receipt: rec.receipt, message }] });
      requestHaptic(message === "photoAdded" ? "success" : "error");
      await refresh();
    }));
  } finally { photosInFlight = false; }
}

let started = false;
export function startSyncLoop() {
  if (started || typeof window === "undefined") return;
  started = true;
  void loadSavedReports().then(() => syncNow());
  window.addEventListener("online", () => void syncNow());
  window.setInterval(() => {
    if (snapshot.ops.some((o) => o.state === "pending") || snapshot.photosWaiting > 0) void syncNow();
  }, 30_000);
}
