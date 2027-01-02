import { createFileRoute } from "@tanstack/react-router";
import { LawScreen } from "@/components/law/LawScreen";

export const Route = createFileRoute("/law")({
  head: () => ({
    meta: [
      { title: "Look up the law — CivicSphere NG" },
      { name: "description", content: "Search the Electoral Act 2026 and read the exact words of the law." },
      { property: "og:title", content: "Look up the law — CivicSphere NG" },
      { property: "og:description", content: "Search the Electoral Act 2026 and read the exact words of the law." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: LawScreen,
});
