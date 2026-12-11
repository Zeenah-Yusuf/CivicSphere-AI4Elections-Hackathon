import { createFileRoute } from "@tanstack/react-router";
import { HelpScreen } from "@/components/help/HelpScreen";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "Help me step by step — CivicSphere NG" },
      { name: "description", content: "A simple step-by-step voting guide for older people and people with disabilities. Tap or speak." },
      { property: "og:title", content: "Help me step by step — CivicSphere NG" },
      { property: "og:description", content: "A simple step-by-step voting guide for older people and people with disabilities. Tap or speak." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: HelpScreen,
});
