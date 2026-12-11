import { createFileRoute } from "@tanstack/react-router";
import { ReceiptsScreen } from "@/components/report/ReceiptsScreen";

export const Route = createFileRoute("/receipts")({
  head: () => ({
    meta: [
      { title: "Track my report — CivicSphere NG" },
      { name: "description", content: "Track what happened to the reports you sent." },
      { property: "og:title", content: "Track my report — CivicSphere NG" },
      { property: "og:description", content: "Track what happened to the reports you sent." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: ReceiptsScreen,
});
