import { Link } from "@tanstack/react-router";
import {
  ArrowRight,
  CheckCircle2,
  ClipboardCheck,
  ExternalLink,
  HandHelping,
  Languages,
  MapPin,
  Megaphone,
  MessageCircleQuestion,
  Receipt,
  SearchCheck,
  Settings,
  ShieldCheck,
  WifiOff,
} from "lucide-react";
import { useAppSettings } from "@/lib/app-settings";
import type { MessageKey } from "@/lib/i18n";
import teamLogo from "@/assets/nexus-safesphere-team-logo.png.asset.json";

const ACTIONS = [
  { to: "/ask", title: "askTitle", description: "homeAskDesc", icon: MessageCircleQuestion },
  { to: "/unit", title: "unitTitle", description: "homeUnitDesc", icon: MapPin },
  { to: "/report", title: "reportTitle", description: "homeReportDesc", icon: Megaphone },
  { to: "/rumours", title: "rumoursTitle", description: "homeRumoursDesc", icon: SearchCheck },
] as const satisfies readonly { to: string; title: MessageKey; description: MessageKey; icon: typeof MapPin }[];

export function HomeScreen() {
  const { t } = useAppSettings();

  return (
    <div className="space-y-8 pb-4 sm:space-y-10">
      <section aria-labelledby="home-title" className="rounded-3xl border border-border bg-card p-5 sm:p-8">
        <p className="inline-flex items-center gap-2 rounded-full bg-secondary px-3 py-1.5 text-sm font-bold text-secondary-foreground">
          <ShieldCheck aria-hidden className="size-4" />
          {t("homeEyebrow")}
        </p>
        <h1 id="home-title" className="mt-5 font-display text-3xl font-extrabold leading-tight tracking-tight sm:text-5xl">
          {t("homeTitle")} <span className="text-primary">{t("homeTitleAccent")}</span>
        </h1>
        <p className="mt-4 max-w-xl text-lg text-muted-foreground">{t("homeIntro")}</p>
        <Link to="/ask" className="mt-6 grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3 rounded-2xl border-2 border-primary bg-background p-3 text-left hover:bg-secondary/40 sm:flex">
          <MessageCircleQuestion aria-hidden className="size-6 shrink-0 text-primary" />
          <span className="min-w-0 flex-1 font-semibold text-muted-foreground">{t("starter1")}</span>
          <span className="col-span-2 inline-flex min-h-12 shrink-0 items-center justify-center gap-1 rounded-xl bg-primary px-4 font-bold text-primary-foreground">
            {t("homePrimaryCta")}<ArrowRight aria-hidden className="size-5" />
          </span>
        </Link>
        <ul className="mt-4 flex flex-wrap gap-2">
          {(["starter2", "starter3", "starter4"] as const).map((key) => (
            <li key={key}>
              <Link to="/ask" className="tap-target rounded-full border border-border bg-background px-4 text-base font-medium hover:border-primary">{t(key)}</Link>
            </li>
          ))}
        </ul>
        <div className="mt-6 flex flex-wrap gap-3">
          <Link to="/" className="tap-target gap-2 rounded-xl bg-accent px-5 font-bold text-accent-foreground">
            <HandHelping aria-hidden className="size-6" />{t("tabHelp")}
          </Link>
          <Link to="/unit" className="tap-target gap-2 rounded-xl border border-border px-5 font-bold hover:border-primary">
            <MapPin aria-hidden className="size-6 text-primary" />{t("homeSecondaryCta")}
          </Link>
        </div>
      </section>

      <ul aria-label={t("homeTrustTitle")} className="grid gap-3 sm:grid-cols-3">
        {([
          { key: "homeTrustNonpartisan", icon: CheckCircle2 },
          { key: "homeTrustOffline", icon: WifiOff },
          { key: "homeTrustAccessible", icon: Languages },
        ] satisfies readonly { key: MessageKey; icon: typeof CheckCircle2 }[]).map(({ key, icon: Icon }) => (
          <li key={key} className="flex min-h-14 items-center gap-3 rounded-xl bg-secondary px-4 py-3 font-semibold text-secondary-foreground">
            <Icon aria-hidden className="size-5 shrink-0" />
            {t(key)}
          </li>
        ))}
      </ul>

      <section aria-labelledby="explore-title">
        <div className="mb-5">
          <p className="text-sm font-bold uppercase tracking-widest text-primary">{t("appName")}</p>
          <h2 id="explore-title" className="mt-1 font-display text-3xl font-bold tracking-tight">{t("homeExploreTitle")}</h2>
          <p className="mt-2 text-lg text-muted-foreground">{t("homeExploreIntro")}</p>
        </div>
        <div className="grid gap-4 sm:grid-cols-2">
          {ACTIONS.map(({ to, title, description, icon: Icon }) => (
            <Link key={to} to={to} className="group flex min-h-44 flex-col rounded-2xl border border-border bg-card p-5 transition-colors hover:border-primary hover:bg-secondary/40">
              <div className="flex items-start justify-between gap-4">
                <span className="flex size-12 items-center justify-center rounded-xl bg-secondary text-secondary-foreground">
                  <Icon aria-hidden className="size-6" />
                </span>
                <ArrowRight aria-hidden className="size-6 text-primary transition-transform group-hover:translate-x-1" />
              </div>
              <h3 className="mt-4 text-xl font-bold">{t(title)}</h3>
              <p className="mt-1 text-muted-foreground">{t(description)}</p>
            </Link>
          ))}
        </div>
        <Link to="/reviewer" className="group mt-4 flex min-h-20 items-center gap-4 rounded-2xl border border-border bg-muted p-5 transition-colors hover:border-primary">
          <span className="flex size-12 shrink-0 items-center justify-center rounded-xl bg-background text-primary">
            <ClipboardCheck aria-hidden className="size-6" />
          </span>
          <span className="min-w-0 flex-1">
            <span className="block text-xl font-bold">{t("reviewerTitle")}</span>
            <span className="mt-1 block text-muted-foreground">{t("homeReviewerDesc")}</span>
          </span>
          <ArrowRight aria-hidden className="size-6 shrink-0 text-primary transition-transform group-hover:translate-x-1" />
        </Link>
      </section>

      <nav aria-label={t("homeMoreNav")} className="grid gap-3 sm:grid-cols-2">
        <Link to="/receipts" className="flex min-h-14 items-center gap-3 rounded-xl border border-border bg-card px-4 font-semibold transition-colors hover:border-primary">
          <Receipt aria-hidden className="size-6 text-primary" />
          <span className="flex-1">{t("viewReceipts")}</span>
          <ArrowRight aria-hidden className="size-5 text-primary" />
        </Link>
        <Link to="/settings" className="flex min-h-14 items-center gap-3 rounded-xl border border-border bg-card px-4 font-semibold transition-colors hover:border-primary">
          <Settings aria-hidden className="size-6 text-primary" />
          <span className="flex-1">{t("homeSettingsCta")}</span>
          <ArrowRight aria-hidden className="size-5 text-primary" />
        </Link>
      </nav>

      <section aria-labelledby="official-title" className="rounded-2xl border border-border bg-muted p-5 sm:p-6">
        <h2 id="official-title" className="text-xl font-bold">{t("homeOfficialTitle")}</h2>
        <p className="mt-2 text-muted-foreground">{t("homeOfficialText")}</p>
        <a href="https://cvr.inecnigeria.org" target="_blank" rel="noopener noreferrer" className="mt-4 inline-flex min-h-12 items-center gap-2 rounded-xl border-2 border-primary px-4 font-bold text-primary">
          {t("homeOfficialCta")}<ExternalLink aria-hidden className="size-5" />
        </a>
      </section>

      <section aria-labelledby="team-title" className="flex flex-col items-center gap-5 rounded-3xl border border-border bg-card p-6 text-center sm:flex-row sm:text-left">
        <img src={teamLogo.url} alt={t("teamLogoAlt")} width={1032} height={378} className="w-56 max-w-full shrink-0" loading="lazy" />
        <div>
          <p className="text-sm font-bold uppercase tracking-widest text-primary">{t("homeTeamKicker")}</p>
          <h2 id="team-title" className="mt-1 font-display text-2xl font-bold">{t("teamName")}</h2>
          <p className="mt-2 text-muted-foreground">{t("homeTeamDescription")}</p>
        </div>
      </section>
    </div>
  );
}
