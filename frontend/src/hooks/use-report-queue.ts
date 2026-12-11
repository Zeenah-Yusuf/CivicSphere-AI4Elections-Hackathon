import { useEffect, useSyncExternalStore } from "react";
import { getQueueSnapshot, getServerSnapshot, loadSavedReports, subscribeQueue } from "@/lib/report-queue";

export function useReportQueue() {
  useEffect(() => { void loadSavedReports(); }, []);
  return useSyncExternalStore(subscribeQueue, getQueueSnapshot, getServerSnapshot);
}
