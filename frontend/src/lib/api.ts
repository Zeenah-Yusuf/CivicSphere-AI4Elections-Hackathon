// CivicSphere NG API client. Base URL comes from VITE_API_BASE_URL.
import type * as T from "./api-types";
import { requestHaptic } from "./haptics";

export const API_BASE_URL: string = (
  (import.meta.env["VITE_API_BASE_URL"] as string | undefined) ?? "https://civicsphere-ng.duckdns.org"
).replace(/\/$/, "");

export type ApiErrorKind = "network" | "validation" | "rate_limited" | "auth" | "unavailable" | "server" | "http";

export class ApiError extends Error {
  constructor(public kind: ApiErrorKind, public status: number | null, public body: unknown, message: string) {
    super(message);
    this.name = "ApiError";
  }
}

// --- error banner pub/sub -------------------------------------------------
type Listener = (e: ApiError | null) => void;
const listeners = new Set<Listener>();
export function onApiError(fn: Listener) {
  listeners.add(fn);
  return () => void listeners.delete(fn);
}
export function clearApiError() {
  listeners.forEach((l) => l(null));
}
function emit(e: ApiError) {
  listeners.forEach((l) => l(e));
}

// --- admin key: kept in memory only --------------------------------------
let adminKey: string | null = null;
export function setAdminKey(key: string | null) {
  adminKey = key && key.trim() ? key.trim() : null;
}
export function hasAdminKey() {
  return adminKey !== null;
}

function kindForStatus(s: number): ApiErrorKind {
  if (s === 422) return "validation";
  if (s === 429) return "rate_limited";
  if (s === 401) return "auth";
  if (s === 503) return "unavailable";
  if (s >= 500) return "server";
  return "http";
}

type Query = Record<string, string | number | undefined>;

interface ReqOpts { blob?: boolean; method?: "GET" | "POST"; body?: unknown; form?: FormData; query?: Query; admin?: boolean; silent?: boolean; timeoutMs?: number }

async function request<R>(path: string, opts: ReqOpts = {}): Promise<R> {
  const url = new URL(`${API_BASE_URL}/v1${path}`);
  for (const [k, v] of Object.entries(opts.query ?? {})) if (v !== undefined && v !== "") url.searchParams.set(k, String(v));
  const headers: Record<string, string> = { Accept: "application/json" };
  if (opts.body !== undefined) headers["Content-Type"] = "application/json";
  if (opts.admin) {
    if (!adminKey) throw new ApiError("auth", 401, null, "Admin key required");
    headers["X-API-Key"] = adminKey;
  }
  let res: Response;
  try {
    res = await fetch(url, {
      method: opts.method ?? "GET",
      headers,
      body: opts.form ?? (opts.body !== undefined ? JSON.stringify(opts.body) : null),
      signal: AbortSignal.timeout(opts.timeoutMs ?? 15_000),
    });
  } catch (cause) {
    const err = new ApiError("network", null, cause, "Network request failed");
    if (!opts.silent) requestHaptic("error");
    emit(err);
    throw err;
  }
  if (res.ok && opts.blob) return (await res.blob()) as R;
  const text = await res.text();
  let data: unknown = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = text;
  }
  if (!res.ok) {
    const kind = kindForStatus(res.status);
    const err = new ApiError(kind, res.status, data, `Request failed (${res.status})`);
    // Voice handles its own feedback and stt_disabled state silently.
    if (!opts.silent) requestHaptic("error");
    if (!opts.silent && kind !== "validation") emit(err);
    throw err;
  }
  return data as R;
}

/** Full URL for an answer's audio file. */
export const audioUrl = (path: string) => `${API_BASE_URL}${path}`;

export const api = {
  // Health
  health: () => request<T.HealthResponse>("/health"),
  healthDb: () => request<T.DbHealthResponse>("/health/db"),

  // Voter assistant
  ask: (body: T.AskRequest) => request<T.AskResponse>("/ask", { method: "POST", body }),
  voiceAsk: ({ audio, language, pu_id, filename }: T.VoiceAskRequest) => {
    const form = new FormData();
    form.append("audio", audio, filename ?? "question.webm");
    form.append("language", language);
    if (pu_id) form.append("pu_id", pu_id);
    return request<T.VoiceAskResponse>("/voice/ask", { method: "POST", form, silent: true, timeoutMs: 60_000 });
  },

  voiceTranscribe: ({ audio, language, filename }: T.VoiceTranscribeRequest) => {
    const form = new FormData();
    form.append("audio", audio, filename ?? "answer.webm");
    form.append("language", language);
    return request<T.VoiceTranscribeResponse>("/voice/transcribe", { method: "POST", form, silent: true, timeoutMs: 60_000 });
  },

  // Look up the law
  lawSearch: (body: T.LawSearchRequest) => request<T.LawSearchResponse>("/law/search", { method: "POST", body }),

  // Places and units
  states: () => request<T.ListResponse<string>>("/geo/states"),
  lgas: (state: string) => request<T.ListResponse<string>>("/geo/lgas", { query: { state } }),
  wards: (lga: string) => request<T.ListResponse<string>>("/geo/wards", { query: { lga } }),
  units: (ward: string) => request<T.ListResponse<T.PollingUnit>>("/units", { query: { ward } }),
  unitSpine: (puId: string) => request<T.UnitSpine>(`/units/${encodeURIComponent(puId)}/spine`),

  // Claim desk
  claim: (body: T.ClaimRequest) => request<T.ClaimResponse>("/claim", { method: "POST", body }),

  // Observe
  report: (body: T.ReportOperation) => request<T.ReportResponse>("/report", { method: "POST", body }),
  sync: (body: T.SyncRequest) => request<T.SyncResponse>("/sync", { method: "POST", body }),
  receipt: (code: string) => request<T.ReceiptResponse>(`/receipt/${encodeURIComponent(code)}`, { silent: true, timeoutMs: 10_000 }),
  deleteReport: (body: T.DeleteReportRequest) => request<T.DeleteReportResponse>("/report/delete", { method: "POST", body }),
  observeSummary: () => request<T.ObserveSummary>("/observe/summary"),

  // Result checker
  checkResult: (body: T.ResultCheckRequest) => request<T.ResultCheckResponse>("/result/check", { method: "POST", body, admin: true }),
  resultFlags: (q: T.ResultFlagsQuery = {}) => request<T.StoredFlagsResponse>("/result/flags", { query: { ...q }, admin: true }),
  scanResults: () => request<T.ResultScanResponse>("/result/scan", { method: "POST", admin: true }),

  // Photo evidence (callers show their own messages)
  reportPhoto: (receipt: string, deleteCode: string, photo: Blob) => {
    const form = new FormData();
    form.append("receipt", receipt); form.append("delete_code", deleteCode); form.append("photo", photo, "photo.jpg");
    return request<T.PhotoUploadResponse>("/report/photo", { method: "POST", form, silent: true, timeoutMs: 15_000 });
  },
  claimPhoto: (reviewItemId: number, uploadToken: string, photo: Blob) => {
    const form = new FormData();
    form.append("review_item_id", String(reviewItemId)); form.append("upload_token", uploadToken); form.append("photo", photo, "photo.jpg");
    return request<T.PhotoUploadResponse>("/claim/photo", { method: "POST", form, silent: true, timeoutMs: 60_000 });
  },
  queuePhotos: (id: number) => request<T.QueuePhotosResponse>(`/queue/${id}/photos`, { admin: true }),
  evidence: (photoId: string) => request<Blob>(`/evidence/${encodeURIComponent(photoId)}`, { admin: true, blob: true, timeoutMs: 30_000 }),

  // Review queue
  queue: (q: T.QueueQuery = {}) => request<T.QueueResponse>("/queue", { query: { status: "open", ...q }, admin: true }),
  resolveQueueItem: (id: number, body: T.ResolveRequest) =>
    request<unknown>(`/queue/${id}/resolve`, { method: "POST", body, admin: true }),

  // Shield
  verifyChain: () => request<T.VerifyChainResponse>("/verify-chain", { admin: true }),
};
