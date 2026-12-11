import { createFileRoute } from "@tanstack/react-router";
import { RumoursScreen } from "@/components/rumours/RumoursScreen";

export const Route = createFileRoute("/rumours")({
  head: () => ({
    meta: [
      { title: "Check a rumour — CivicSphere NG" },
      { name: "description", content: "Send an election rumour for review by a fact-checker." },
      { property: "og:title", content: "Check a rumour — CivicSphere NG" },
      { property: "og:description", content: "Send an election rumour for review by a fact-checker." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: RumoursScreen,
});
