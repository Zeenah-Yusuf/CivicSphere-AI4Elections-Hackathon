// @lovable.dev/vite-tanstack-config already includes TanStack, React, Tailwind, paths, nitro etc. — do NOT add them manually.
import { defineConfig } from "@lovable.dev/vite-tanstack-config";
import { VitePWA } from "vite-plugin-pwa";

export default defineConfig({
  tanstackStart: {
    server: { entry: "server" },
  },
  vite: {
    plugins: [
      VitePWA({
        registerType: "autoUpdate",
        injectRegister: null,
        devOptions: { enabled: false },
        outDir: "dist/client",
        filename: "sw.js",
        manifestFilename: "manifest.webmanifest",
        includeAssets: ["favicon.png", "icons/apple-touch-icon.png", "brand/*.webp"],
        manifest: {
          name: "CivicSphere NG",
          short_name: "CivicSphere",
          description: "Nonpartisan voter information and civic reporting for Nigeria.",
          start_url: "/",
          scope: "/",
          display: "standalone",
          background_color: "#FBF8F1",
          theme_color: "#0B6B3A",
          icons: [
            { src: "/icons/icon-192.png", sizes: "192x192", type: "image/png" },
            { src: "/icons/icon-512.png", sizes: "512x512", type: "image/png" },
            { src: "/icons/icon-512.png", sizes: "512x512", type: "image/png", purpose: "maskable" },
          ],
        },
        workbox: {
          navigateFallback: null,
          globPatterns: ["**/*.{js,css,png,webp,svg,webmanifest,woff2}"],
          runtimeCaching: [
            {
              urlPattern: ({ request, url }) =>
                request.mode === "navigate" && url.origin === self.location.origin && !url.pathname.startsWith("/~oauth"),
              handler: "NetworkFirst",
              options: { networkTimeoutSeconds: 4 },
            },
            {
              urlPattern: ({ url }) => url.origin === self.location.origin && url.pathname.startsWith("/__l5e/assets-v1/"),
              handler: "NetworkFirst",
              options: { cacheName: "civicsphere-brand", networkTimeoutSeconds: 4 },
            },
          ],
        },
      }),
    ],
  },
});
