import { afterEach, describe, expect, it, vi } from "vitest";
import { registerServiceWorker } from "@/lib/pwa";

afterEach(() => { vi.unstubAllGlobals(); vi.unstubAllEnvs(); });
describe("preview-safe offline registration", () => {
  it("never registers an app shell worker in development and removes only stale app workers", async () => {
    vi.stubEnv("PROD", false);
    const appUnregister = vi.fn().mockResolvedValue(true);
    const messagingUnregister = vi.fn().mockResolvedValue(true);
    const register = vi.fn();
    vi.stubGlobal("navigator", { serviceWorker: { register, getRegistrations: async () => [
      { active: { scriptURL: "https://example.com/sw.js" }, unregister: appUnregister },
      { active: { scriptURL: "https://example.com/firebase-messaging-sw.js" }, unregister: messagingUnregister },
    ] } });
    await registerServiceWorker();
    expect(register).not.toHaveBeenCalled();
    expect(appUnregister).toHaveBeenCalledOnce();
    expect(messagingUnregister).not.toHaveBeenCalled();
  });
});