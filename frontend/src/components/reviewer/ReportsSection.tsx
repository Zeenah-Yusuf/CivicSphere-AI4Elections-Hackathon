import { ReviewerPhotos } from "./ReviewerPhotos";
import { useEffect, useId, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, ChevronRight, Clock, FileText, Flag, Loader2 } from "lucide-react";
import { ApiError, api } from "@/lib/api";
import type { QueueItem, ResolveRequest } from "@/lib/api-types";
import { useAppSettings } from "@/lib/app-settings";
import { CATEGORIES, catKey } from "@/components/report/ReportScreen";
import { requestHaptic } from "@/lib/haptics";
import { Drawer, DrawerContent, DrawerDescription, DrawerHeader, DrawerTitle } from "@/components/ui/drawer";
import { LoadingSkeleton } from "@/components/shell/LoadingSkeleton";
import { Button } from "@/components/ui/button";
import { PriorityBar } from "./ReviewerScreen";

const isAuthError = (e: unknown) => e instanceof ApiError && e.status === 401;
type View = "open" | "resolved";

function StatusBadge({ status }: { status: QueueItem["report_status"] }) {
  const { t } = useAppSettings();
  if (status === "handled") return <span className="inline-flex items-center gap-1 rounded-full border-2 border-primary bg-secondary px-2 py-0.5 text-sm font-bold text-secondary-foreground"><Check aria-hidden className="size-4" />{t("reportStatusHandled")}</span>;
  if (status === "under_review") return <span className="inline-flex items-center gap-1 rounded-full border-2 border-warning-border bg-warning px-2 py-0.5 text-sm font-bold text-warning-foreground"><Flag aria-hidden className="size-4" />{t("status_under_review")}</span>;
  return <span className="inline-flex items-center gap-1 rounded-full border-2 border-border bg-muted px-2 py-0.5 text-sm font-bold"><Clock aria-hidden className="size-4" />{t("status_received")}</span>;
}

export function ReportsSection({ onAuthError }: { onAuthError: () => void }) {
  const { t } = useAppSettings();
  const qc = useQueryClient();
  const [view, setView] = useState<View>("open");
  const [category, setCategory] = useState("");
  const [unit, setUnit] = useState("");
  const [selected, setSelected] = useState<QueueItem | null>(null);
  const [note, setNote] = useState("");
  const [noteMissing, setNoteMissing] = useState(false);
  const [saved, setSaved] = useState<"" | "review" | "handled">("");
  const ids = { cat: useId(), unit: useId(), note: useId() };

  const list = useQuery({
    queryKey: ["reviewer", "reports", view],
    queryFn: () => api.queue({ module: "observe", status: view, limit: 200 }),
    retry: (n, e) => !isAuthError(e) && n < 1,
  });
  useEffect(() => { if (isAuthError(list.error)) onAuthError(); }, [list.error, onAuthError]);

  const resolve = useMutation({
    mutationFn: ({ item, decision }: { item: QueueItem; decision: ResolveRequest["decision"] }) =>
      api.resolveQueueItem(item.id, { decision, ...(note.trim() ? { note: note.trim() } : {}) }),
    onSuccess: (_r, { item, decision }) => {
      requestHaptic("success");
      if (decision === "needs_followup") {
        const updated = { ...item, report_status: "under_review" };
        qc.setQueryData(["reviewer", "reports", "open"], (old: { items: QueueItem[] } | undefined) =>
          old ? { ...old, items: old.items.map((i) => (i.id === item.id ? updated : i)) } : old);
        setSelected(updated);
        setSaved("review");
      } else {
        qc.setQueryData(["reviewer", "reports", "open"], (old: { items: QueueItem[] } | undefined) =>
          old ? { ...old, items: old.items.filter((i) => i.id !== item.id) } : old);
        setSelected(null);
        setSaved("handled");
      }
      setNote("");
      void qc.invalidateQueries({ queryKey: ["reviewer"] });
    },
    onError: (e) => { if (isAuthError(e)) onAuthError(); },
  });

  const items = list.data?.items ?? [];
  const units = [...new Set(items.map((i) => i.pu_id))].sort();
  const shown = items.filter((i) => (!category || i.category === category) && (!unit || i.pu_id === unit));
  const open = (item: QueueItem) => { setSelected(item); setNote(""); setNoteMissing(false); setSaved(""); resolve.reset(); };
  const decide = (decision: ResolveRequest["decision"]) => {
    if (!selected) return;
    if (decision === "confirmed" && !note.trim()) { setNoteMissing(true); return; }
    setNoteMissing(false);
    resolve.mutate({ item: selected, decision });
  };
  const catName = (c: QueueItem["category"]) => (c ? t(catKey(c)) : "—");

  return (
    <section aria-labelledby="reports-heading" className="space-y-5 rounded-2xl border-2 border-border bg-card p-4 sm:p-5">
      <div className="flex items-start gap-3">
        <FileText aria-hidden className="mt-1 size-7 shrink-0 text-primary" />
        <div><h2 id="reports-heading" className="text-2xl font-bold">{t("reportsTabTitle")}</h2><p className="mt-1 text-muted-foreground">{t("reportsTabIntro")}</p></div>
      </div>

      <div className="grid grid-cols-2 gap-2 sm:max-w-md">
        {(["open", "resolved"] as const).map((v) => (
          <Button variant="unstyled" key={v} type="button" aria-pressed={view === v} onClick={() => { setView(v); setSaved(""); }}
            className="min-h-12 rounded-xl border-2 border-input px-2 font-semibold aria-pressed:border-primary aria-pressed:bg-primary aria-pressed:text-primary-foreground">
            {t(v === "open" ? "reportsOpen" : "handledTabTitle")}
          </Button>
        ))}
      </div>

      <div className="grid gap-3 sm:grid-cols-2">
        <div>
          <label htmlFor={ids.cat} className="mb-1 block font-semibold">{t("categoryLabel")}</label>
          <select id={ids.cat} value={category} onChange={(e) => setCategory(e.target.value)} className="min-h-14 w-full rounded-xl border-2 border-input bg-background px-4 text-lg">
            <option value="">{t("reportsAllCategories")}</option>
            {CATEGORIES.map((c) => <option key={c} value={c}>{t(catKey(c))}</option>)}
          </select>
        </div>
        <div>
          <label htmlFor={ids.unit} className="mb-1 block font-semibold">{t("reportsUnitFilter")}</label>
          <select id={ids.unit} value={unit} onChange={(e) => setUnit(e.target.value)} className="min-h-14 w-full rounded-xl border-2 border-input bg-background px-4 text-lg">
            <option value="">{t("reportsAllUnits")}</option>
            {units.map((u) => <option key={u} value={u}>{u}</option>)}
          </select>
        </div>
      </div>

      {saved && <p role="status" className="rounded-xl border-2 border-primary bg-secondary p-3 font-semibold text-secondary-foreground">{t(saved === "review" ? "reportUnderReviewSaved" : "reportHandledSaved")}</p>}
      {list.isPending && <LoadingSkeleton />}
      {list.isError && (
        <div role="alert" className="rounded-xl border-2 border-danger-border bg-danger p-4 text-danger-foreground">
          <p className="font-semibold">{isAuthError(list.error) ? t("reviewerKeyNotAccepted") : t("loadFailed")}</p>
          {!isAuthError(list.error) && <Button variant="unstyled" type="button" onClick={() => void list.refetch()} className="mt-2 min-h-12 rounded-xl border-2 border-danger-border bg-background px-4 font-bold text-foreground">{t("retry")}</Button>}
        </div>
      )}
      {list.data && !list.isError && (shown.length ? (
        <ul className="space-y-3">
          {shown.map((item) => (
            <li key={item.id} className="space-y-3 rounded-xl border-2 border-border bg-background p-4">
              <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
                <h3 className="text-lg font-bold">{item.receipt ?? `#${item.id}`}</h3>
                <StatusBadge status={view === "resolved" ? "handled" : item.report_status} />
              </div>
              <p className="font-semibold">{catName(item.category)} <span className="font-normal text-muted-foreground">· {item.pu_id}</span></p>
              <PriorityBar value={item.priority} />
              {view === "open" && (
                <Button variant="unstyled" type="button" onClick={() => open(item)} aria-label={`${t("openReport")} ${item.receipt ?? item.id}`}
                  className="flex min-h-12 w-full items-center justify-center gap-2 rounded-xl border-2 border-primary px-4 font-bold text-primary sm:w-auto">
                  {t("openReport")}<ChevronRight aria-hidden className="size-5" />
                </Button>
              )}
              {view === "resolved" && <p>{item.summary}</p>}
            </li>
          ))}
        </ul>
      ) : <p className="rounded-xl bg-muted p-4 text-muted-foreground">{t(view === "open" ? "reportsEmpty" : "reportsHandledEmpty")}</p>)}

      <Drawer open={selected !== null} onOpenChange={(o) => { if (!o && !resolve.isPending) setSelected(null); }}>
        <DrawerContent className="max-h-[90dvh] overflow-y-auto px-4 pb-8">
          {selected && (
            <div className="mx-auto w-full max-w-2xl">
              <DrawerHeader className="px-0 text-left">
                <DrawerTitle className="text-2xl">{t("reportDetailTitle")} #{selected.id}</DrawerTitle>
                <DrawerDescription className="text-base">{catName(selected.category)} · {selected.pu_id}</DrawerDescription>
              </DrawerHeader>
              <div className="space-y-5">
                <p className="text-lg"><span className="font-semibold">{t("reportReceipt")}:</span> <span className="font-mono font-bold">{selected.receipt ?? "—"}</span></p>
                <StatusBadge status={selected.report_status} />
                <p className="text-lg">{selected.summary}</p>
                <ReviewerPhotos item={selected} />
                {saved === "review" && <p role="status" className="font-semibold text-primary">{t("reportUnderReviewSaved")}</p>}
                <div>
                  <label htmlFor={ids.note} className="block text-lg font-semibold">{t("reportNoteLabel")}</label>
                  <p id={`${ids.note}-warn`} className="mb-2 rounded-lg border-2 border-warning-border bg-warning p-3 font-semibold text-warning-foreground">{t("reportNoteWarning")}</p>
                  <textarea id={ids.note} rows={4} maxLength={1000} value={note} onChange={(e) => { setNote(e.target.value); setNoteMissing(false); }}
                    aria-describedby={`${ids.note}-warn${noteMissing ? ` ${ids.note}-err` : ""}`} aria-invalid={noteMissing}
                    className="w-full rounded-xl border-2 border-input bg-background p-4 text-lg" />
                  {noteMissing && <p id={`${ids.note}-err`} role="alert" className="mt-1 font-semibold text-danger-foreground">{t("reportNoteRequired")}</p>}
                </div>
                {resolve.isError && (
                  <p role="alert" className="rounded-xl border-2 border-danger-border bg-danger p-4 font-semibold text-danger-foreground">
                    {isAuthError(resolve.error) ? t("reviewerKeyNotAccepted") : t("resolveFailed")}
                  </p>
                )}
                <div className="grid gap-3 sm:grid-cols-2">
                  <Button variant="unstyled" type="button" disabled={resolve.isPending} onClick={() => decide("needs_followup")}
                    className="flex min-h-14 items-center justify-center gap-2 rounded-xl border-2 border-primary bg-background px-3 font-bold text-primary disabled:opacity-60">
                    {resolve.isPending && resolve.variables?.decision === "needs_followup" ? <Loader2 aria-hidden className="size-5 animate-spin" /> : <Flag aria-hidden className="size-5" />}{t("markUnderReview")}
                  </Button>
                  <Button variant="unstyled" type="button" disabled={resolve.isPending} onClick={() => decide("confirmed")}
                    className="flex min-h-14 items-center justify-center gap-2 rounded-xl bg-primary px-3 font-bold text-primary-foreground disabled:opacity-60">
                    {resolve.isPending && resolve.variables?.decision === "confirmed" ? <Loader2 aria-hidden className="size-5 animate-spin" /> : <Check aria-hidden className="size-5" />}{t("markHandled")}
                  </Button>
                </div>
                <Button variant="unstyled" type="button" disabled={resolve.isPending} onClick={() => setSelected(null)} className="min-h-12 w-full rounded-xl px-4 font-semibold underline">{t("close")}</Button>
              </div>
            </div>
          )}
        </DrawerContent>
      </Drawer>
    </section>
  );
}
