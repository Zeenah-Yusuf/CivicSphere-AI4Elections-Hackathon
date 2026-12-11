import { useId, useState, type FormEvent } from "react";
import { Link } from "@tanstack/react-router";
import { ArrowLeft, Search } from "lucide-react";
import { useAppSettings } from "@/lib/app-settings";
import { useReportQueue } from "@/hooks/use-report-queue";
import type { StoredReceipt } from "@/lib/report-queue";
import { ReceiptRow } from "./ReceiptRow";
import { Button } from "@/components/ui/button";
import { LoadingSkeleton } from "@/components/shell/LoadingSkeleton";
import { loadSavedReports } from "@/lib/report-queue";

export function ReceiptsScreen() {
  const { t } = useAppSettings();
  const { receipts, ready, storageError } = useReportQueue();
  const codeId = useId();
  const [code, setCode] = useState("");
  const [checked, setChecked] = useState<string | null>(null);

  const onCheck = (e: FormEvent) => {
    e.preventDefault();
    const c = code.trim().toUpperCase();
    if (c) setChecked(c);
  };
  const saved = checked ? receipts.find((r) => r.receipt.toUpperCase() === checked) : undefined;
  const typed: StoredReceipt | null = checked && !saved
    ? { receipt: checked, operation_id: "", category: "information_gap", pu_id: "", created_at: new Date(0).toISOString() }
    : null;

  return (
    <section aria-labelledby="page-title" className="space-y-6">
      <Link to="/report" className="tap-target gap-2 rounded-lg font-semibold text-primary"><ArrowLeft aria-hidden className="size-5" />{t("backToReport")}</Link>
      <div>
        <h1 id="page-title" className="text-3xl font-bold tracking-tight">{t("trackTitle")}</h1>
        <p className="mt-2 text-lg text-muted-foreground">{t("trackIntro")}</p>
      </div>

      <form onSubmit={onCheck} className="space-y-2">
        <label htmlFor={codeId} className="block text-lg font-semibold">{t("trackCodeLabel")}</label>
        <div className="flex flex-col gap-2 sm:flex-row">
          <input id={codeId} value={code} onChange={(e) => setCode(e.target.value)} placeholder="RCPT-…" autoComplete="off" spellCheck={false} maxLength={40}
            className="min-h-14 w-full rounded-xl border-2 border-input bg-background px-4 font-mono text-lg" />
          <Button type="submit" disabled={!code.trim()} className="flex min-h-14 shrink-0 items-center justify-center gap-2 rounded-xl bg-primary px-6 text-lg font-bold text-primary-foreground disabled:opacity-60">
            <Search aria-hidden className="size-5" />{t("trackCheck")}
          </Button>
        </div>
      </form>
      {typed && <ul><ReceiptRow key={typed.receipt} r={typed} saved={false} /></ul>}

      <section aria-labelledby="saved-title" className="space-y-3">
        <h2 id="saved-title" className="text-2xl font-bold">{t("trackSaved")}</h2>
        {storageError && <div role="alert" className="space-y-2"><p>{t("reportStorageFallback")}</p><Button variant="outline" onClick={() => void loadSavedReports()}>{t("retry")}</Button></div>}
        {!ready ? <LoadingSkeleton /> : receipts.length === 0 ? (
          <div className="space-y-3 rounded-xl bg-muted p-4">
            <p className="text-muted-foreground">{t("trackEmpty")}</p>
            <Link to="/report" className="inline-flex min-h-12 items-center rounded-xl border-2 border-primary px-4 font-bold text-primary">{t("trackGoReport")}</Link>
          </div>
        ) : (
          <ul className="space-y-3">{receipts.map((r) => <ReceiptRow key={r.receipt} r={r} />)}</ul>
        )}
      </section>
    </section>
  );
}
