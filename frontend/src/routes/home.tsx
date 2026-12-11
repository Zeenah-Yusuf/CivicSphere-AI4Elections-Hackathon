import { createFileRoute } from "@tanstack/react-router";
import { HomeScreen } from "@/components/home/HomeScreen";

export const Route = createFileRoute("/home")({
  head: () => ({
    meta: [
      { title: "CivicSphere NG — Clear answers. Confident participation." },
      { name: "description", content: "Nonpartisan voter information, polling-unit details, anonymous reporting and rumour checks for Nigeria." },
      { property: "og:title", content: "CivicSphere NG — Clear answers. Confident participation." },
      { property: "og:description", content: "Nonpartisan voter information, polling-unit details, anonymous reporting and rumour checks for Nigeria." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: HomeScreen,
});
