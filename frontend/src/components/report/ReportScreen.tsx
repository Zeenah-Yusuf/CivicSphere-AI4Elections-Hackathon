import { useId, useState, type FormEvent } from "react";
import { Link } from "@tanstack/react-router";
import { Clock, ExternalLink, EyeOff, ShieldAlert, Loader2, MapPin, Receipt, RefreshCw, Send, Trash2, XCircle } from "lucide-react";
import { useAppSettings } from "@/lib/app-settings";
import { discardOp, enqueueReport, loadSavedReports, syncNow } from "@/lib/report-queue";
import { useReportQueue } from "@/hooks/use-report-queue";
import type { ReportCategory } from "@/lib/api-types";
import type { MessageKey } from "@/lib/i18n";
import { requestHaptic } from "@/lib/haptics";
import { Button } from "@/components/ui/button";
import { ReceiptRow } from "./ReceiptRow";
import { LoadingSkeleton } from "@/components/shell/LoadingSkeleton";
import { takeReportCategory } from "@/lib/next-page";
import { PhotoPicker } from "@/components/photo/PhotoPicker";

export const CATEGORIES: ReportCategory[] = [
  "queue_management", "logistics_delay", "intimidation", "positive_practice",
  "accessibility_barrier", "equipment_failure", "information_gap",
];
export const catKey = (c: string) => `cat_${c}` as MessageKey;
const MAX = 1000;

export function ReportScreen() {
  const { t, selectedUnitId } = useAppSettings();
  const { ops, receipts, syncing, lastError, ready, storageError, photosWaiting, photoMessage, photoResults = [] } = useReportQueue();
  const ids = { cat: useId(), desc: useId() };
  const [category, setCategory] = useState<ReportCategory | "">(() => takeReportCategory() ?? "");
  const [description, setDescription] = useState("");
  const [photos, setPhotos] = useState<Blob[]>([]);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [saveFailed, setSaveFailed] = useState(false);
  const canSubmit = !!selectedUnitId && !!category && description.trim().length > 0 && description.length <= MAX && !saving;

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!canSubmit || !selectedUnitId || !category) return;
    setSaving(true);
    setSaved(false);
    setSaveFailed(false);
    try {
      await enqueueReport({ pu_id: selectedUnitId, category, description: description.trim(), has_photo_evidence: photos.length > 0 }, photos);
      setCategory(""); setDescription(""); setPhotos([]); setSaved(true);
      requestHaptic("success");
    } catch {
      setSaveFailed(true);
      requestHaptic("error");
    } finally {
      setSaving(false);
    }
  };

  return (
    <section aria-labelledby="page-title" className="space-y-6">
      <div>
        <h1 id="page-title" className="text-3xl font-bold tracking-tight">{t("reportTitle")}</h1>
        <p className="mt-2 text-lg text-muted-foreground">{t("reportIntro")}</p>
      </div>

      <p className="flex items-start gap-3 rounded-xl border-2 border-primary bg-secondary p-4 font-semibold text-secondary-foreground">
        <EyeOff aria-hidden className="mt-0.5 size-6 shrink-0" />{t("noIdentity")}
      </p>

      <a href="tel:112" className="flex min-h-12 items-start gap-3 rounded-xl border-2 border-primary p-4 font-bold text-primary underline-offset-4 hover:underline">
        <ShieldAlert aria-hidden className="mt-0.5 size-6 shrink-0" />{t("emergency112")}
      </a>

      <p className="font-semibold text-muted-foreground">{t("reportPrivacy")}</p>

      <form onSubmit={onSubmit} className="space-y-5" noValidate>
        <div className="rounded-xl border-2 border-border p-4">
          <p className="flex items-center gap-2 font-semibold"><MapPin aria-hidden className="size-5" />{t("activeUnit")}</p>
          {selectedUnitId ? (
            <p className="mt-1 text-xl font-bold">{selectedUnitId} <span className="text-sm font-semibold text-muted-foreground">· {t("simulatedData")}</span></p>
          ) : (
            <div className="mt-1 space-y-2">
              <p role="alert" className="text-danger-foreground">{t("unitRequired")}</p>
              <Link to="/unit" className="inline-flex min-h-12 items-center rounded-xl border-2 border-primary px-4 font-bold text-primary">{t("chooseUnit")}</Link>
            </div>
          )}
        </div>

        <div className="space-y-1">
          <label htmlFor={ids.cat} className="block text-lg font-semibold">{t("categoryLabel")}</label>
          <select id={ids.cat} required value={category} onChange={(e) => setCategory(e.target.value as ReportCategory)}
            className="block min-h-14 w-full rounded-xl border-2 border-input bg-background px-4 text-lg">
            <option value="">{t("choose")}</option>
            {CATEGORIES.map((c) => <option key={c} value={c}>{t(catKey(c))}</option>)}
          </select>
        </div>

        <div className="space-y-1">
          <label htmlFor={ids.desc} className="block text-lg font-semibold">{t("descriptionLabel")}</label>
          <p id={`${ids.desc}-hint`} className="text-muted-foreground">{t("descriptionHint")}</p>
          <textarea id={ids.desc} required rows={4} maxLength={MAX} value={description} onChange={(e) => setDescription(e.target.value)}
            aria-describedby={`${ids.desc}-hint ${category === "accessibility_barrier" ? `${ids.desc}-accessibility-hint ` : ""}${ids.desc}-count`}
            className="block w-full rounded-xl border-2 border-input bg-background p-4 text-lg" />
          {category === "accessibility_barrier" && <p id={`${ids.desc}-accessibility-hint`} className="text-muted-foreground">{t("accessibilityBarrierHint")}</p>}
          <p id={`${ids.desc}-count`} className="text-right text-sm text-muted-foreground">{MAX - description.length} {t("charsLeft")}</p>
        </div>

        <PhotoPicker photos={photos} onChange={setPhotos} />

        <Button type="submit" disabled={!canSubmit}
          className="flex min-h-14 w-full items-center justify-center gap-2 rounded-xl bg-primary px-6 text-lg font-bold text-primary-foreground disabled:opacity-60 sm:w-auto">
          {saving ? <Loader2 aria-hidden className="size-6 animate-spin" /> : <Send aria-hidden className="size-6" />}{t("submitReport")}
        </Button>
        <p role="status" aria-live="polite" className="font-semibold text-primary">{saved ? t("reportSaved") : ""}</p>
        {photosWaiting > 0 && <p role="status" className="font-semibold">{t("photoWaiting")}</p>}
        {photoResults.length > 0 ? <ul className="space-y-2">{photoResults.map((result, index) => <li key={result.id} role="status" className={result.message === "photoAdded" ? "font-semibold text-primary" : "font-semibold text-destructive"}>{result.receipt} · {t("photoAlt")} {index + 1}: {t(result.message)}</li>)}</ul> : photoMessage && <p role="status" className={photoMessage === "photoAdded" ? "font-semibold text-primary" : "font-semibold text-destructive"}>{t(photoMessage)}</p>}
        {saveFailed && <p role="alert" className="rounded-xl border-2 border-danger-border bg-danger p-4 font-semibold text-danger-foreground">{t("reportSaveFailed")}</p>}
      </form>

      <section aria-labelledby="queue-title" className="space-y-3">
        <div className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2">
          <h2 id="queue-title" className="text-2xl font-bold">{t("waitingToSend")} <span className="text-muted-foreground">({ops.length})</span></h2>
          {ops.some((o) => o.state === "pending") && (
            <Button type="button" onClick={() => void syncNow()} disabled={syncing} className="tap-target gap-2 rounded-xl border-2 border-primary px-3 font-semibold text-primary disabled:opacity-60">
              <RefreshCw aria-hidden className={`size-5 ${syncing ? "animate-spin" : ""}`} />{syncing ? t("sending") : t("sendNow")}
            </Button>
          )}
        </div>
        {lastError && <p role="status" className="text-warning-foreground">{t("syncFailed")}</p>}
        {storageError && <div role="alert" className="space-y-2"><p>{t("reportStorageFallback")}</p><Button variant="outline" onClick={() => void loadSavedReports()}>{t("retry")}</Button></div>}
        {!ready ? <LoadingSkeleton /> : ops.length === 0 ? <p className="text-muted-foreground">{t("nothingWaiting")}</p> : (
          <ul className="space-y-2">
            {ops.map((o) => (
              <li key={o.operation_id} className="space-y-1 rounded-xl border-2 border-border p-3">
                <div className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2">
                  <p className="min-w-0 font-bold">{t(catKey(o.category))}</p>
                  {o.state === "pending" ? (
                    <span className="inline-flex items-center gap-1 rounded-full border-2 border-warning-border bg-warning px-2 py-0.5 text-sm font-bold text-warning-foreground"><Clock aria-hidden className="size-4" />{t("pending")}</span>
                  ) : (
                    <span className="inline-flex items-center gap-1 rounded-full border-2 border-danger-border bg-danger px-2 py-0.5 text-sm font-bold text-danger-foreground"><XCircle aria-hidden className="size-4" />{t("rejected")}</span>
                  )}
                </div>
                <p className="text-sm text-muted-foreground">{o.pu_id} · {new Date(o.client_timestamp).toLocaleString()}</p>
                <p className="line-clamp-2">{o.description}</p>
                {o.state === "rejected" && (
                  <div className="flex items-center justify-between gap-2">
                    <p className="text-sm">{o.reject_reason?.replace(/_/g, " ")}</p>
                    <Button type="button" onClick={() => void discardOp(o.operation_id)} className="tap-target gap-1 rounded-lg px-2 text-sm font-semibold underline"><Trash2 aria-hidden className="size-4" />{t("remove")}</Button>
                  </div>
                )}
              </li>
            ))}
          </ul>
        )}
      </section>

      {receipts.length > 0 && <section aria-labelledby="sent-reports-title" className="space-y-3">
        <h2 id="sent-reports-title" className="text-2xl font-bold">{t("sentReports")}</h2>
        <ul className="space-y-3">{receipts.slice(0, 3).map((r) => <ReceiptRow key={r.receipt} r={r} />)}</ul>
      </section>}

      <section aria-labelledby="serious-title" className="space-y-3 rounded-xl border-2 border-warning-border bg-warning p-4 text-warning-foreground">
        <h2 id="serious-title" className="flex items-center gap-2 text-2xl font-bold"><ShieldAlert aria-hidden className="size-6 shrink-0" />{t("seriousTitle")}</h2>
        <p>{t("seriousText")}</p>
        <a href="https://inecnigeria.org/contact-us/" target="_blank" rel="noopener noreferrer"
          className="inline-flex min-h-12 items-center gap-2 rounded-xl border-2 border-warning-border bg-background px-4 font-bold text-foreground underline">
          {t("seriousLink")}<ExternalLink aria-hidden className="size-5" />
        </a>
      </section>

      <Link to="/receipts" className="flex min-h-14 items-center justify-center gap-2 rounded-xl border-2 border-primary px-5 text-lg font-bold text-primary">
        <Receipt aria-hidden className="size-6" />{t("viewReceipts")}
      </Link>
    </section>
  );
}
