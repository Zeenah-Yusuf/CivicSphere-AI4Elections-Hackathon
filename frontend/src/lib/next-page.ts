// next_page from /v1/ask, /v1/voice/ask and /v1/voice/transcribe: pure mapping plus a one-shot prefill store.
import type { MessageKey } from "./i18n";
import type { ReportCategory } from "./api-types";

export type NextPageName = "unit" | "report" | "rumours" | "track" | "ask";
export interface NextPage { page: NextPageName; category: string | null }

export const NEXT_PAGE_TARGETS: Record<NextPageName, { to: "/unit" | "/report" | "/rumours" | "/receipts" | "/ask"; label: MessageKey }> = {
  unit: { to: "/unit", label: "helpActUnit" },
  report: { to: "/report", label: "helpActReport" },
  rumours: { to: "/rumours", label: "helpActRumour" },
  track: { to: "/receipts", label: "helpActTrack" },
  ask: { to: "/ask", label: "helpActAsk" },
};

export function parseNextPage(value: unknown): NextPage | null {
  if (!value || typeof value !== "object") return null;
  const page = (value as { page?: unknown }).page;
  if (typeof page !== "string" || !(page in NEXT_PAGE_TARGETS)) return null;
  const category = (value as { category?: unknown }).category;
  return { page: page as NextPageName, category: typeof category === "string" ? category : null };
}

const REPORT_CATEGORIES: readonly string[] = [
  "queue_management", "logistics_delay", "intimidation", "positive_practice",
  "accessibility_barrier", "equipment_failure", "information_gap", "other",
];
/** Maps "cat_queue_management" (or "queue_management") to a known report category. */
export function toReportCategory(category: string | null): ReportCategory | null {
  if (!category) return null;
  const key = category.startsWith("cat_") ? category.slice(4) : category;
  return REPORT_CATEGORIES.includes(key) ? (key as ReportCategory) : null;
}

// Memory only, consumed once by the target screen.
let pending: { category: ReportCategory | null; claimText: string | null } | null = null;
export function setNextPagePrefill(next: NextPage, words: string) {
  pending = {
    category: next.page === "report" ? toReportCategory(next.category) : null,
    claimText: next.page === "rumours" && words.trim() ? words.trim() : null,
  };
}
export function takeReportCategory(): ReportCategory | null { const v = pending?.category ?? null; if (pending) pending.category = null; return v; }
export function takeClaimText(): string | null { const v = pending?.claimText ?? null; if (pending) pending.claimText = null; return v; }
