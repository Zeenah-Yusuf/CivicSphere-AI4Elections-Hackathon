// Single service-worker registration wrapper. Never registers in dev, iframes or Lovable previews.
import { isPreviewHost, OFFLINE_SHELL_PATHS } from "./offline-rules";
import logo from "@/assets/civicsphere-logo-emblem.png.asset.json";
import fullLogo from "@/assets/civicsphere-logo-full.png.asset.json";
import teamLogo from "@/assets/nexus-safesphere-team-logo.png.asset.json";

function isRefusedContext(): boolean {
  if (!import.meta.env.PROD) return true;
  try {
    if (window.self !== window.top) return true;
  } catch {
    return true;
  }
  if (isPreviewHost(window.location.hostname)) return true;
  if (new URLSearchParams(window.location.search).get("sw") === "off") return true;
  return false;
}

async function unregisterAppWorkers() {
  const regs = await navigator.serviceWorker.getRegistrations();
  await Promise.allSettled(
    regs
      .filter((r) => (r.active ?? r.waiting ?? r.installing)?.scriptURL.endsWith("/sw.js"))
      .map((r) => r.unregister()),
  );
}

export async function registerServiceWorker() {
  if (typeof window === "undefined" || !("serviceWorker" in navigator)) return;
  if (isRefusedContext()) {
    await unregisterAppWorkers().catch(() => undefined);
    return;
  }
  try {
    const registration = await navigator.serviceWorker.register("/sw.js", { scope: "/" });
    const cacheName = `workbox-runtime-${registration.scope}`;
    const cache = await caches.open(cacheName);
    // Warm every public shell so unvisited tabs also open offline after installation.
    await Promise.allSettled(OFFLINE_SHELL_PATHS.map(async (path) => {
      await cache.add(path);
    }));
    const brandCache = await caches.open("civicsphere-brand");
    await Promise.allSettled([logo.url, fullLogo.url, teamLogo.url].map(async (path) => {
      if (!(await brandCache.match(path))) await brandCache.add(path);
    }));
    await registration.update().catch(() => undefined);
  } catch {
    // ignore: offline caching is best-effort
  }
}
