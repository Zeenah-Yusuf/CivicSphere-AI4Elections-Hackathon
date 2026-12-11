import { createFileRoute } from "@tanstack/react-router";
import { AboutScreen } from "@/components/about/AboutScreen";

export const Route = createFileRoute("/about")({
  head: () => ({
    meta: [
      { title: "About this app — CivicSphere NG" },
      { name: "description", content: "How CivicSphere NG uses approved answers, protects privacy and keeps people in charge." },
      { property: "og:title", content: "About this app — CivicSphere NG" },
      { property: "og:description", content: "How CivicSphere NG uses approved answers, protects privacy and keeps people in charge." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: AboutScreen,
});
