import { Skeleton } from "@/components/ui/skeleton";
import { useOnline } from "@/hooks/use-online";
import { useAppSettings } from "@/lib/app-settings";

export function LoadingSkeleton({ label, rows = 3 }: { label?: string; rows?: number }) {
  const { t } = useAppSettings();
  const online = useOnline();
  if (!online) return <p role="status" className="py-3 text-muted-foreground">{t("offlineShell")}</p>;
  return (
    <div role="status" aria-live="polite" aria-busy="true" className="space-y-3 py-3">
      <span className="sr-only">{label ?? t("loading")}</span>
      <div aria-hidden="true" className="space-y-3">
        {Array.from({ length: rows }, (_, i) => <Skeleton key={i} className={i === 0 ? "h-6 w-2/3" : "h-14 w-full"} />)}
      </div>
    </div>
  );
}