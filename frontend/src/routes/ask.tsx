import { createFileRoute } from "@tanstack/react-router";
import { AskScreen } from "@/components/ask/AskScreen";

export const Route = createFileRoute("/ask")({
  head: () => ({
    meta: [
      { title: "Ask a voting question — CivicSphere NG" },
      { name: "description", content: "Ask nonpartisan questions about voting in Nigeria and get sourced answers." },
      { property: "og:title", content: "Ask a voting question — CivicSphere NG" },
      { property: "og:description", content: "Ask nonpartisan questions about voting in Nigeria and get sourced answers." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: AskScreen,
});
