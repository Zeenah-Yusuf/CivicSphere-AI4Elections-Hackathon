import { AlertTriangle, CloudRain, ShieldAlert, Info, Accessibility } from "lucide-react";
import type { Advisory } from "@/lib/api-types";
import type { MessageKey } from "@/lib/i18n";
import { useAppSettings } from "@/lib/app-settings";

const STYLE: Record<string, { cls: string; label: MessageKey; Icon: typeof Info }> = {
  climate: { cls: "border-info-border bg-info text-info-foreground", label: "advisoryClimate", Icon: CloudRain },
  access: { cls: "border-warning-border bg-warning text-warning-foreground", label: "advisoryAccess", Icon: Accessibility },
  verification: { cls: "border-danger-border bg-danger text-danger-foreground", label: "advisoryVerification", Icon: ShieldAlert },
};
const OTHER = { cls: "border-border bg-muted text-foreground", label: "advisoryOther" as MessageKey, Icon: AlertTriangle };

export function AdvisoryList({ advisories }: { advisories: Advisory[] }) {
  const { t } = useAppSettings();
  if (!advisories.length) return null;
  return (
    <ul className="space-y-3">
      {advisories.map((a, i) => {
        const s = STYLE[a.kind] ?? OTHER;
        return (
          <li key={i} className={`flex gap-3 rounded-xl border-2 border-l-8 p-4 ${s.cls}`}>
            <s.Icon aria-hidden className="mt-0.5 size-6 shrink-0" />
            <div className="min-w-0">
              <p className="font-bold">{t(s.label)}</p>
              <p className="text-base">{a.message}</p>
              {a.source && <p className="mt-1 text-sm opacity-90">{a.source}</p>}
            </div>
          </li>
        );
      })}
    </ul>
  );
}
