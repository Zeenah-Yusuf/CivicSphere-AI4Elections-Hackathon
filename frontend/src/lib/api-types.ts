// Types for the CivicSphere NG API contract (all paths under /v1).
import type { Lang } from "./i18n";
import type { NextPage } from "./next-page";

export type Language = Lang;

export interface HealthResponse { status: string }
export interface DbHealthResponse { status: string; database: string }

export interface Advisory { kind: "climate" | "access" | "verification" | (string & {}); message: string; source: string }

export interface AskRequest { text: string; language: Language; pu_id?: string }
export interface AskResponse {
  status: "answered" | "abstained" | "handoff";
  text: string;
  citation: string | null;
  source_id: string | null;
  source_date: string | null;
  language: Language;
  answer_language: Language;
  answer_review_status: "approved" | "draft_needs_review";
  abstain_reason: string | null;
  module: "claim" | "observe" | null;
  score: number | null;
  margin: number | null;
  advisories: Advisory[];
  audio_url: string | null;
  next_page?: NextPage | null;
}
export interface VoiceAskRequest { audio: Blob; language: Language; pu_id?: string; filename?: string }
export interface VoiceTranscribeRequest { audio: Blob; language: Language; filename?: string }
export type SttEngine = "yarngpt" | "naijavox";
export interface VoiceTranscribeResponse { transcript: string; language?: Language; stt_engine?: SttEngine; confirm_transcript?: boolean; next_page?: NextPage | null }
export interface VoiceAskResponse extends AskResponse { transcript: string; confirm_transcript: boolean; stt_engine?: SttEngine }

export interface ListResponse<T> { items: T[]; note?: string }
export interface PollingUnit {
  pu_id: string; state: string; lga: string; ward: string; settlement: string;
  registered_voters: number; accessible_venue: boolean; has_grid_power: boolean;
  network_coverage: string; distance_to_lga_hq_km: number; climate_risk: string;
}
export interface OpenItem { id: number; module: string; priority: number; summary: string }
export interface UnitSpine { unit: PollingUnit; advisories: Advisory[]; open_items: OpenItem[] }

export type ClaimChannel = "whatsapp" | "facebook" | "x_post" | "sms" | "other";
export interface ClaimRequest {
  text: string; language: Language; pu_id?: string; channel?: ClaimChannel;
  media_attached?: boolean; spread_estimate?: number;
}
export type ClaimLabel = "false" | "true" | "misleading" | "unverifiable";
export interface ClaimResponse {
  status: "queued"; review_item_id: number; upload_token?: string; priority: number; suggested_label: ClaimLabel | null;
  similar_claims: { claim_id: number; label: ClaimLabel | null; similarity: number }[]; note: string;
}

export type ReportCategory =
  | "queue_management" | "logistics_delay" | "intimidation" | "positive_practice"
  | "accessibility_barrier" | "equipment_failure" | "information_gap";
export interface ReportOperation {
  operation_id: string; pu_id: string; category: ReportCategory; description: string;
  severity_hint: number | null; has_photo_evidence: boolean; client_timestamp: string;
}
export interface ReportResponse { operation_id: string; status: "accepted" | "duplicate" | "rejected"; receipt: string; severity: number; delete_code?: string }
export interface DeleteReportRequest { receipt: string; delete_code: string }
export interface DeleteReportResponse { status?: string; deleted?: boolean }
export interface SyncRequest { client_id: string; operations: ReportOperation[] }
export interface SyncResponse {
  accepted: string[]; duplicates: string[];
  rejected: { operation_id: string; reason: string }[];
  receipts: Record<string, string | { receipt: string; delete_code?: string }>;
  delete_codes?: Record<string, string>;
}
export interface ReceiptResponse {
  receipt: string; status: "received" | "under_review" | "handled";
  category: ReportCategory; severity: number; received_at: string;
  outcome_note?: string | null; updated_at?: string | null;
}
export type CountCell = number | "<5";
export type ObserveSummary = Record<string, unknown>;

export interface ResultCheckRequest {
  registered_voters: number; accredited_voters: number;
  votes_a: number; votes_b: number; votes_c: number; votes_d: number; votes_e: number;
  rejected_votes: number;
}
export interface ResultFlag { rule: string; score: number; priority: string; explanation: string; benign_explanations: string[] }
export interface ResultCheckResponse { flags: ResultFlag[]; note: string }
export interface ResultFlagsQuery { unit?: string; priority?: "high" | "low"; limit?: number }
export type StoredFlagsResponse = ListResponse<ResultFlag & { pu_id?: string; id?: number }>;
export interface ResultScanResponse {
  units_flagged?: number;
  alerts_per_1000?: number;
  watchlist?: number;
  watchlist_count?: number;
  note?: string;
}

export type QueueModule = "claim" | "result" | "observe";
export interface QueueQuery { status?: string; module?: QueueModule; pu_id?: string; limit?: number }
export interface QueueItem {
  id: number; module: QueueModule; pu_id: string; priority: number; summary: string; status: string;
  photo_count?: number;
  receipt?: string | null; category?: ReportCategory | null; report_status?: "received" | "under_review" | "handled" | (string & {}) | null;
}
export interface PhotoUploadResponse { status: "stored"; photo_id: string; photos: number; max_photos: number; note?: string }
export interface QueuePhotosResponse { items: { photo_id: string; width: number; height: number; created_at: string }[] }
export interface QueueResponse { open_by_module: Partial<Record<QueueModule, number>>; items: QueueItem[] }
export interface ResolveRequest { decision: "confirmed" | "dismissed" | "needs_followup"; note?: string }

export type VerifyChainResponse =
  | { valid: true; entries_checked: number; head_hash: string }
  | { valid: false; first_broken_id: number; reason: string };

// Look up the law: sections of the Electoral Act 2026, word for word
export interface LawSearchRequest { text: string; language: Language }
export interface LawSectionResult {
  doc: string; section: number; title: string; part: string | null; page: number | null;
  text: string; matched: string; score: number;
}
export interface LawSearchResponse {
  status: "found" | "none" | "refused" | "unavailable";
  results: LawSectionResult[];
  pdf_url: string;
  reason: string | null;
  top_score: number | null;
}
