import { useEffect, useState } from "react";
import { Images, Loader2, ShieldAlert } from "lucide-react";
import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";
import type { QueueItem } from "@/lib/api-types";
import { useAppSettings } from "@/lib/app-settings";

/** Fetches evidence with the in-memory key header; images shown via object URLs, revoked on close. */
export function ReviewerPhotos({ item }: { item: QueueItem }) {
  const { t } = useAppSettings();
  const count = item.photo_count ?? 0;
  const [open, setOpen] = useState(false);
  const [urls, setUrls] = useState<string[]>([]);
  const [state, setState] = useState<"idle" | "loading" | "error">("idle");

  useEffect(() => {
    if (!open) return;
    let cancelled = false;
    const made: string[] = [];
    setState("loading");
    (async () => {
      try {
        const list = await api.queuePhotos(item.id);
        for (const p of list.items) {
          const blob = await api.evidence(p.photo_id);
          if (cancelled) return;
          const u = URL.createObjectURL(blob);
          made.push(u);
          setUrls([...made]);
        }
        if (!cancelled) setState("idle");
      } catch { if (!cancelled) setState("error"); }
    })();
    return () => { cancelled = true; made.forEach((u) => URL.revokeObjectURL(u)); setUrls([]); };
  }, [open, item.id]);

  if (count <= 0) return null;
  return (
    <div className="space-y-3">
      <Button variant="unstyled" type="button" aria-expanded={open} onClick={() => setOpen((o) => !o)}
        className="flex min-h-14 w-full items-center justify-center gap-2 rounded-xl border-2 border-primary px-4 text-lg font-bold text-primary sm:w-auto">
        <Images aria-hidden className="size-6 shrink-0" />{t("viewPhotos")} ({count})
      </Button>
      {open && (
        <div className="space-y-3">
          <p role="note" className="flex items-start gap-2 rounded-xl border-2 border-warning-border bg-warning p-3 font-semibold text-warning-foreground">
            <ShieldAlert aria-hidden className="mt-0.5 size-5 shrink-0" />{t("photosReviewerWarning")}
          </p>
          {state === "loading" && <Loader2 aria-hidden className="size-6 animate-spin" />}
          {state === "error" && <p role="alert" className="font-semibold text-destructive">{t("photoFailed")}</p>}
          <ul className="grid gap-3 sm:grid-cols-2">
            {urls.map((u, i) => <li key={u}><img src={u} alt={`${t("photoAlt")} ${i + 1}`} className="w-full rounded-xl border border-border" onContextMenu={(e) => e.preventDefault()} /></li>)}
          </ul>
        </div>
      )}
    </div>
  );
}
