import { useId, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Check, CheckCircle2, Inbox, Loader2, RefreshCw, Search, Trash2, Volume2 } from "lucide-react";
import { AlertDialog, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogTitle, AlertDialogTrigger } from "@/components/ui/alert-dialog";
import { Button } from "@/components/ui/button";
import { LoadingSkeleton } from "@/components/shell/LoadingSkeleton";
import { speak } from "@/lib/speech";
import { ApiError, api } from "@/lib/api";
import { useAppSettings } from "@/lib/app-settings";
import { deleteStoredReport, removeReceiptFromDevice, type StoredReceipt } from "@/lib/report-queue";
import type { MessageKey } from "@/lib/i18n";

const STEPS = ["received", "under_review", "handled"] as const;
const STEP_ICONS = { received: Inbox, under_review: Search, handled: CheckCircle2 } as const;

export function ReceiptRow({ r, saved = true }: { r: StoredReceipt; saved?: boolean }) {
  const { t, lang } = useAppSettings();
  const codeId = useId();
  const [code, setCode] = useState("");
  const [confirming, setConfirming] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [speechFailed, setSpeechFailed] = useState(false);
  const [failed, setFailed] = useState(false);
  const [removing, setRemoving] = useState(false);
  const [removeFailed, setRemoveFailed] = useState(false);
  const q = useQuery({ queryKey: ["receipt", r.receipt], queryFn: () => api.receipt(r.receipt), retry: false, enabled: !r.deleted });
  const idx = q.data ? STEPS.indexOf(q.data.status) : -1;
  const deleteCode = r.delete_code ?? code.trim();

  async function removeReport() {
    if (!deleteCode || deleting) return;
    setDeleting(true);
    setFailed(false);
    try {
      await deleteStoredReport(r, deleteCode);
      setConfirming(false);
    } catch {
      setFailed(true);
    } finally {
      setDeleting(false);
    }
  }

  async function removeLocalReceipt() {
    if (removing) return;
    setRemoving(true);
    setRemoveFailed(false);
    try { await removeReceiptFromDevice(r); }
    catch { setRemoveFailed(true); }
    finally { setRemoving(false); }
  }

  return (
    <li className="space-y-4 rounded-lg border-2 border-border bg-card p-4">
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0">
          <p className="text-sm text-muted-foreground">{t("receiptNumber")}</p>
          <h3 className="font-mono text-lg font-bold">{r.receipt}</h3>
          <p className="text-sm text-muted-foreground">{q.data || r.operation_id ? <>{t(`cat_${q.data?.category ?? r.category}` as MessageKey)}{r.pu_id ? ` · ${r.pu_id}` : ""}</> : null}</p>
        </div>
        {!r.deleted && <Button type="button" variant="ghost" onClick={() => void q.refetch()} aria-label={`${t("refresh")} ${r.receipt}`} className="tap-target shrink-0">
          <RefreshCw aria-hidden className={q.isFetching ? "animate-spin" : ""} />
        </Button>}
      </div>
      {r.delete_code && <div>
        <p className="text-sm font-semibold">{t("deleteCode")}</p>
        <p className="font-mono text-lg font-bold">{r.delete_code}</p>
      </div>}
      {r.deleted ? <p role="status" className="flex items-center gap-2 font-semibold text-primary"><Check aria-hidden className="size-5" />{t("reportDeleted")}</p> : <>
        <p className="text-sm text-muted-foreground">{t("keepReportCodes")}</p>
        {saved && !r.delete_code && <div className="space-y-2">
          <p className="text-sm text-muted-foreground">{t("missingDeleteCode")}</p>
          <label htmlFor={codeId} className="block font-semibold">{t("deleteCode")}</label>
          <input id={codeId} value={code} onChange={(e) => setCode(e.target.value)} autoComplete="off" maxLength={20} className="min-h-12 w-full rounded-lg border-2 border-input bg-background px-3" />
        </div>}
        {q.isPending && q.isFetching && <LoadingSkeleton />}
        {q.isError && !q.isFetching && (q.error instanceof ApiError && q.error.status === 404
          ? <p role="status" className="text-muted-foreground">{t("receiptNotFound")}</p>
          : <div role="alert" className="space-y-2"><p className="font-semibold text-danger-foreground">{t("trackError")}</p>
              <Button type="button" variant="outline" onClick={() => void q.refetch()} className="tap-target"><RefreshCw aria-hidden />{t("retry")}</Button></div>)}
        {q.data && <>
          <p role="status" aria-live="polite" className="sr-only">{t("trackCurrentStep")}: {t(`status_${q.data.status}` as MessageKey)}</p>
          <ol className="grid grid-cols-3 gap-2">
            {STEPS.map((s, i) => {
              const Icon = STEP_ICONS[s];
              const done = i <= idx;
              return <li key={s} aria-current={i === idx ? "step" : undefined} className="min-w-0 space-y-1 text-center">
                <div className={`h-2 rounded-full ${done ? "bg-primary" : "bg-border"}`} />
                <Icon aria-hidden className={`mx-auto size-6 ${done ? "text-primary" : "text-muted-foreground"}`} />
                <p className={`text-sm ${i === idx ? "font-bold text-primary" : "text-muted-foreground"}`}>{done && i < idx ? <Check aria-hidden className="mr-1 inline size-4" /> : null}{t(`status_${s}` as MessageKey)}</p>
              </li>;
            })}
          </ol>
          {q.data.outcome_note != null && <section aria-labelledby={`${codeId}-message`} className="space-y-2 border-t border-border pt-3">
            <h4 id={`${codeId}-message`} className="text-lg font-bold">{t("reviewerMessage")}</h4>
            <p>{q.data.outcome_note}</p>
            <Button variant="outline" onClick={() => setSpeechFailed(!speak(q.data?.outcome_note ?? "", lang))}><Volume2 aria-hidden />{t("readAloud")}</Button>
            {speechFailed && <p role="status">{t("speechUnavailable")}</p>}
            {q.data.updated_at && <p className="text-sm text-muted-foreground">{t("updatedOn")}: {new Date(q.data.updated_at).toLocaleString()}</p>}
          </section>}
          {q.data.received_at && <p className="text-sm text-muted-foreground">{t("trackReceivedOn")}: {new Date(q.data.received_at).toLocaleString()}</p>}
          {q.data.status === "handled" && <p className="flex items-start gap-2 rounded-lg border-2 border-primary bg-secondary p-3 font-semibold text-secondary-foreground"><CheckCircle2 aria-hidden className="mt-0.5 size-5 shrink-0" />{t("trackHandled")}</p>}
        </>}
        <AlertDialog open={confirming} onOpenChange={(open) => { if (!deleting) setConfirming(open); }}>
          <AlertDialogTrigger asChild><Button variant="outline" disabled={!deleteCode} className="tap-target h-auto whitespace-normal"><Trash2 aria-hidden />{t("deleteMyReport")}</Button></AlertDialogTrigger>
          <AlertDialogContent className="max-h-[90dvh] overflow-y-auto">
            <AlertDialogTitle>{t("deleteMyReport")}</AlertDialogTitle>
            <AlertDialogDescription>{t("confirmReportDeletion")}</AlertDialogDescription>
            <div className="flex flex-wrap gap-2">
              <Button variant="destructive" disabled={deleting} onClick={() => void removeReport()} className="tap-target h-auto whitespace-normal">{deleting ? <Loader2 aria-hidden className="animate-spin" /> : <Trash2 aria-hidden />}{t(deleting ? "deletingReport" : "confirmDeleteReport")}</Button>
              <AlertDialogCancel disabled={deleting}>{t("cancelReportDeletion")}</AlertDialogCancel>
            </div>
            {failed && <p role="alert" className="text-danger-foreground">{t("reportDeleteFailed")}</p>}
          </AlertDialogContent>
        </AlertDialog>
        {!r.delete_code && <div className="space-y-2">
          <Button type="button" variant="outline" disabled={removing} onClick={() => void removeLocalReceipt()} className="tap-target h-auto whitespace-normal">
            {removing ? <Loader2 aria-hidden className="animate-spin" /> : <Trash2 aria-hidden />}{t("removeFromDevice")}
          </Button>
          <p className="text-sm text-muted-foreground">{t("removeFromDeviceHint")}</p>
          {removeFailed && <p role="alert" className="text-danger-foreground">{t("deviceStorageError")}</p>}
        </div>}
        {failed && <p role="alert" className="text-danger-foreground">{t("reportDeleteFailed")}</p>}
      </>}
    </li>
  );
}