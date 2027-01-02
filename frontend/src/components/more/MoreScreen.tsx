import { Link } from "@tanstack/react-router";
import { ChevronRight, ClipboardCheck, Info, MapPin, ReceiptText, Scale, Settings } from "lucide-react";
import { useAppSettings } from "@/lib/app-settings";
import type { UiMessageKey } from "@/lib/ui-messages";

const ITEMS = [
  { to: "/unit", label: "tabUnit", desc: "moreUnitDesc", icon: MapPin },
  { to: "/receipts", label: "trackTitle", desc: "moreTrackDesc", icon: ReceiptText },
  { to: "/law", label: "lawTitle", desc: "moreLawDesc", icon: Scale },
  { to: "/reviewer", label: "tabReviewer", desc: "moreReviewerDesc", icon: ClipboardCheck },
  { to: "/settings", label: "settings", desc: "moreSettingsDesc", icon: Settings },
  { to: "/about", label: "aboutTitle", desc: "moreAboutDesc", icon: Info },
] as const satisfies readonly { to: string; label: UiMessageKey; desc: UiMessageKey; icon: unknown }[];

export function MoreScreen() {
  const { t } = useAppSettings();
  return (
    <section aria-labelledby="page-title" className="space-y-6">
      <h1 id="page-title" className="text-3xl font-bold tracking-tight">{t("tabMore")}</h1>
      <ul className="space-y-3">
        {ITEMS.map(({ to, label, desc, icon: Icon }) => (
          <li key={to}>
            <Link to={to} className="grid min-h-16 grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-4 rounded-xl border border-border bg-card p-4">
              <Icon aria-hidden className="size-7 text-primary" />
              <span className="min-w-0">
                <span className="block text-lg font-bold">{t(label)}</span>
                <span className="block text-muted-foreground">{t(desc)}</span>
              </span>
              <ChevronRight aria-hidden className="size-6 shrink-0" />
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}
