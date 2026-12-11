import { api } from "./api";
import type { QueueItem } from "./api-types";

export const DEMO_UNIT_ID = "SIM-00001";

/** Only the receipt created by this demo may be handled, never a neighbouring report. */
export function findDemoReport(items: QueueItem[], receipt: string | undefined) {
  if (!receipt) return undefined;
  return items.find((item) => item.module === "observe" && item.pu_id === DEMO_UNIT_ID && item.receipt === receipt);
}

export async function resolveDemoClaim(id: number, note: string) {
  await api.resolveQueueItem(id, { decision: "confirmed", note });
}

export async function handleDemoReport(item: QueueItem, receipt: string, note: string) {
  if (item.module !== "observe" || item.pu_id !== DEMO_UNIT_ID || item.receipt !== receipt || !note.trim()) {
    throw new Error("The current demo report and a public note are required");
  }
  await api.resolveQueueItem(item.id, { decision: "confirmed", note: note.trim() });
}