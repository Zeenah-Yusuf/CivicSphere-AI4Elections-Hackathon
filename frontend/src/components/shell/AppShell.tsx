import { useEffect, useRef, useState, type ReactNode } from "react";
import { Link, useNavigate, useRouterState } from "@tanstack/react-router";
import { ArrowLeft, Ellipsis, HandHelping, House, Info, MapPin, ReceiptText, ShieldCheck, Wifi, WifiOff, Languages, Megaphone, MessageCircleQuestion, SearchCheck, Settings } from "lucide-react";
import { useAppSettings } from "@/lib/app-settings";
import { LANGUAGES, type MessageKey } from "@/lib/i18n";
import { registerServiceWorker } from "@/lib/pwa";
import { startSyncLoop } from "@/lib/report-queue";
import { useOnline } from "@/hooks/use-online";
import logoEmblem from "@/assets/civicsphere-logo-emblem.png.asset.json";
import teamLogo from "@/assets/nexus-safesphere-team-logo.png.asset.json";
import { Button } from "@/components/ui/button";
import { LanguagePicker } from "./LanguagePicker";
import { ApiErrorBanner } from "./ApiErrorBanner";
import { Dialog, DialogContent, DialogTitle, DialogClose } from "@/components/ui/dialog";

const TABS = [
  { to: "/", label: "tabHelp", icon: HandHelping },
  { to: "/ask", label: "tabAsk", icon: MessageCircleQuestion },
  { to: "/report", label: "tabReport", icon: Megaphone },
  { to: "/rumours", label: "tabRumours", icon: SearchCheck },
  { to: "/more", label: "tabMore", icon: Ellipsis },
] as const satisfies readonly { to: string; label: MessageKey; icon: unknown }[];

export function AppShell({ children }: { children: ReactNode }) {
  const { t, lang, hasChosenLang, ready, easyMode } = useAppSettings();
  const [pickerOpen, setPickerOpen] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const navRef = useRef<HTMLElement>(null);
  const shellRef = useRef<HTMLDivElement>(null);
  const current = LANGUAGES.find((l) => l.code === lang);
  const showFirstLaunch = ready && !hasChosenLang;
  const online = useOnline();
  const pathname = useRouterState({ select: (state) => state.location.pathname });
  const mainRef = useRef<HTMLElement>(null);
  const previousPath = useRef(pathname);
  const [pageAnnouncement, setPageAnnouncement] = useState("");
  useEffect(() => {
    if (previousPath.current === pathname) return;
    previousPath.current = pathname;
    const frame = requestAnimationFrame(() => {
      const heading = mainRef.current?.querySelector<HTMLElement>("h1");
      if (heading) {
        if (!heading.hasAttribute("tabindex")) heading.setAttribute("tabindex", "-1");
        heading.classList.add("outline-hidden");
        heading.focus();
        setPageAnnouncement(heading.textContent?.trim() ?? "");
      } else mainRef.current?.focus();
    });
    return () => cancelAnimationFrame(frame);
  }, [pathname]);
  const navigate = useNavigate();
  const goBack = () => {
    if (typeof window !== "undefined" && window.history.length > 1) window.history.back();
    else void navigate({ to: "/home" });
  };
  const showPageNav = pathname !== "/" && pathname !== "/home";
  const MORE_PATHS = ["/more", "/unit", "/receipts", "/reviewer", "/settings", "/about"];
  const visibleTabs = easyMode ? TABS.filter((tab) => tab.to === "/" || tab.to === "/ask" || tab.to === "/report") : TABS;

  useEffect(() => {
    void registerServiceWorker();
    startSyncLoop();
  }, []);

  useEffect(() => {
    const nav = navRef.current;
    if (!nav) return;
    const resize = () => shellRef.current?.style.setProperty("--bottom-nav-height", `${nav.getBoundingClientRect().height}px`);
    const observer = new ResizeObserver(resize);
    observer.observe(nav);
    resize();
    return () => observer.disconnect();
  }, []);

  return (
    <div ref={shellRef} className="app-shell flex min-h-dvh flex-col bg-background text-foreground">
      <div role="status" aria-live="polite" className="sr-only">{pageAnnouncement}</div>
      <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:left-2 focus:top-2 focus:z-50 focus:rounded-lg focus:bg-primary focus:px-4 focus:py-3 focus:text-primary-foreground">
        {t("skipToContent")}
      </a>

      <header className="sticky top-0 z-30 border-b border-border bg-background/95 backdrop-blur-sm">
        <div className="mx-auto grid max-w-3xl grid-cols-[minmax(0,1fr)_auto] items-center gap-2 px-4 py-2 sm:flex sm:justify-between">
          <Link to="/home" aria-label={t("home")} className="flex min-h-12 min-w-0 items-center gap-2 rounded-lg">
            <img src={logoEmblem.url} alt="" width={40} height={40} className="size-10 shrink-0" />
            <span className="header-brand min-w-0 text-sm font-bold leading-tight sm:text-lg">
              CivicSphere <span className="text-primary">NG</span>
            </span>
          </Link>
          <div className="flex shrink-0 items-center justify-end gap-1">
            {pathname !== "/home" && (
              <Link
                to="/home"
                aria-label={t("home")}
                activeOptions={{ exact: true }}
                className="header-home tap-target hidden gap-1.5 rounded-full px-2 font-semibold data-[status=active]:bg-secondary data-[status=active]:text-secondary-foreground sm:inline-flex sm:px-3"
              >
                <House aria-hidden className="size-5" />
                <span className="text-sm">{t("home")}</span>
              </Link>
            )}
            <span
              role="status"
              className={`hidden min-h-8 items-center gap-1 rounded-full border-2 px-2 text-xs font-bold sm:inline-flex ${online ? "border-primary text-primary" : "border-warning-border bg-warning text-warning-foreground"}`}
            >
              {online ? <Wifi aria-hidden className="size-4" /> : <WifiOff aria-hidden className="size-4" />}
              <span className="sr-only sm:not-sr-only">{online ? t("online") : t("offlineShort")}</span>
              <span className="sm:hidden" aria-hidden>{online ? "" : "!"}</span>
            </span>
            <Button variant="unstyled"
              type="button"
              onClick={() => setPickerOpen(true)}
              aria-label={`${t("changeLanguage")}: ${current?.native ?? ""}`}
              className="tap-target shrink-0 gap-1 rounded-xl border border-border px-2 font-semibold sm:rounded-full sm:px-3"
            >
              <Languages aria-hidden className="size-5" />
              <span className="uppercase">{lang}</span>
            </Button>
            <Link to="/settings" aria-label={t("settings")} className="tap-target hidden rounded-full sm:inline-flex" activeProps={{ className: "bg-secondary" }}>
              <Settings aria-hidden className="size-6" />
            </Link>
            <Button variant="unstyled" aria-label={t("tabMore")} aria-haspopup="dialog" onClick={() => setMenuOpen(true)} className="tap-target shrink-0 rounded-xl border border-border px-2 sm:hidden">
              <Ellipsis aria-hidden className="size-6" />
            </Button>
          </div>
        </div>
        <ApiErrorBanner />
        {!online && <p role="status" className="mx-auto max-w-3xl bg-warning px-4 py-2 text-sm text-warning-foreground">{t("offlineShell")}</p>}
      </header>

      {showPageNav && (
        <div className="mx-auto flex w-full max-w-3xl flex-wrap items-center gap-2 px-4 pt-4">
          <Button variant="unstyled" type="button" onClick={goBack} className="tap-target gap-2 rounded-full border border-border bg-card px-4 font-semibold text-foreground hover:border-primary">
            <ArrowLeft aria-hidden className="size-5" />
            <span>{t("helpBack")}</span>
          </Button>
        </div>
      )}

      <main ref={mainRef} id="main" tabIndex={-1} className="mx-auto w-full min-w-0 max-w-3xl flex-1 px-4 py-5 outline-hidden sm:py-6">
        {children}
      </main>

      <footer className="app-footer border-t border-border bg-muted px-4 py-4 text-center text-sm text-muted-foreground">
        <div className="mx-auto flex max-w-3xl flex-col items-center justify-center gap-2 sm:flex-row">
          <p>{t("footerNotice")}</p>
          <Link to="/about" className="inline-flex min-h-14 shrink-0 items-center rounded-lg px-3 font-semibold text-primary underline">{t("aboutTitle")}</Link>
        </div>
        <div className="mx-auto mt-3 flex max-w-3xl flex-col items-center justify-center gap-2 border-t border-border pt-3 sm:flex-row">
          <span>{t("builtBy")}</span>
          <img src={teamLogo.url} alt={t("teamName")} width={1032} height={378} className="w-32" loading="lazy" />
        </div>
        <Link to="/demo" className="tap-target mt-2 rounded-lg px-3 text-sm underline">{t("demoTitle")}</Link>
      </footer>

      {pathname !== "/" && (
        <Link
          to="/"
          className="fixed bottom-[calc(var(--bottom-nav-height,5rem)_+_1rem)] right-4 z-40 hidden min-h-14 items-center gap-2 rounded-full bg-primary px-5 font-bold text-primary-foreground shadow-md ring-4 ring-background hover:bg-primary/90 motion-safe:transition-colors sm:flex"
        >
          <HandHelping aria-hidden className="size-6 shrink-0" />
          <span>{t("tabHelp")}</span>
        </Link>
      )}

      <nav ref={navRef} aria-label={t("mainNav")} className="bottom-navigation fixed inset-x-0 bottom-0 z-30 border-t border-border bg-background pb-[env(safe-area-inset-bottom)]">
        <ul className={`mx-auto grid max-w-3xl ${easyMode ? "grid-cols-3" : "grid-cols-5"}`}>
          {visibleTabs.map(({ to, label, icon: Icon }) => (
            <li key={to}>
              <Link
                to={to}
                activeOptions={{ exact: true }}
                aria-current={pathname === to || (to === "/more" && MORE_PATHS.includes(pathname)) ? "page" : undefined}
                className="group flex h-full min-h-20 min-w-0 flex-col items-center justify-center gap-1 px-1 py-2 text-xs font-semibold text-muted-foreground data-[status=active]:text-primary"
              >
                {({ isActive: exact }) => { const isActive = exact || (to === "/more" && MORE_PATHS.includes(pathname)); return (
                  <>
                    <span className={`flex h-8 w-14 items-center justify-center rounded-full ${isActive ? "bg-accent text-accent-foreground" : ""}`}>
                      <Icon aria-hidden className="size-6" />
                    </span>
                    <span className={`w-full whitespace-normal text-center text-[0.875rem] leading-tight [overflow-wrap:normal] [word-break:normal] ${isActive ? "font-bold text-primary" : ""}`}>{t(label)}</span>
                  </>
                ); }}
              </Link>
            </li>
          ))}
        </ul>
      </nav>

      <Dialog open={menuOpen} onOpenChange={setMenuOpen}>
        <DialogContent aria-describedby={undefined} className="sm:max-w-md">
          <DialogTitle>{t("tabMore")}</DialogTitle>
          <p className="flex items-center gap-2 text-sm font-semibold text-primary">{online ? <Wifi aria-hidden className="size-5" /> : <WifiOff aria-hidden className="size-5" />}{t(online ? "online" : "offlineShort")}</p>
          <div className="grid gap-2">
            {([
              { to: "/home", label: "home", icon: House },
              { to: "/unit", label: "unitTitle", icon: MapPin },
              { to: "/receipts", label: "viewReceipts", icon: ReceiptText },
              { to: "/reviewer", label: "reviewerTitle", icon: ShieldCheck },
              { to: "/settings", label: "settings", icon: Settings },
              { to: "/about", label: "aboutTitle", icon: Info },
            ] as const).map(({ to, label, icon: Icon }) => <DialogClose key={to} asChild><Link to={to} className="tap-target justify-start gap-3 rounded-xl border border-border bg-card px-4 py-3 font-semibold"><Icon aria-hidden className="size-5 shrink-0" /><span className="min-w-0">{t(label)}</span></Link></DialogClose>)}
          </div>
        </DialogContent>
      </Dialog>

      {(showFirstLaunch || pickerOpen) && (
        <LanguagePicker firstLaunch={showFirstLaunch} onClose={() => setPickerOpen(false)} />
      )}
    </div>
  );
}
