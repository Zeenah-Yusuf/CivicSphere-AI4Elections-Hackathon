import { createFileRoute } from "@tanstack/react-router";
import { ReportScreen } from "@/components/report/ReportScreen";

export const Route = createFileRoute("/report")({
  head: () => ({
    meta: [
      { title: "Report what you see — CivicSphere NG" },
      { name: "description", content: "Report queues, delays or problems at a polling unit, even offline." },
      { property: "og:title", content: "Report what you see — CivicSphere NG" },
      { property: "og:description", content: "Report queues, delays or problems at a polling unit, even offline." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: ReportScreen,
});
