import type { ReactNode } from "react";
import { Construction } from "lucide-react";
import { useAppSettings } from "@/lib/app-settings";
import type { MessageKey } from "@/lib/i18n";

export function Placeholder({ title, intro, simulated, children }: { title: MessageKey; intro: MessageKey; simulated?: boolean; children?: ReactNode }) {
  const { t } = useAppSettings();
  return (
    <section aria-labelledby="page-title" className="space-y-5">
      <div>
        <h1 id="page-title" className="text-3xl font-bold tracking-tight">{t(title)}</h1>
        <p className="mt-2 text-lg text-muted-foreground">{t(intro)}</p>
        {simulated && (
          <p className="mt-3 inline-block rounded-full border-2 border-accent bg-accent/20 px-3 py-1 text-sm font-semibold">{t("simulatedData")}</p>
        )}
      </div>
      {children ?? (
        <div className="flex items-center gap-3 rounded-2xl border-2 border-dashed border-border bg-muted p-6">
          <Construction aria-hidden className="size-8 shrink-0 text-primary" />
          <p className="text-lg font-medium">{t("comingSoon")}</p>
        </div>
      )}
    </section>
  );
}
