import { createFileRoute } from "@tanstack/react-router";
import { MoreScreen } from "@/components/more/MoreScreen";

export const Route = createFileRoute("/more")({
  head: () => ({
    meta: [
      { title: "More — CivicSphere NG" },
      { name: "description", content: "Your place to vote, tracking your report, reviewer tools and settings." },
      { property: "og:title", content: "More — CivicSphere NG" },
      { property: "og:description", content: "Your place to vote, tracking your report, reviewer tools and settings." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: MoreScreen,
});
