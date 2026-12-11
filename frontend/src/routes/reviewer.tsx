import { createFileRoute } from "@tanstack/react-router";
import { ReviewerScreen } from "@/components/reviewer/ReviewerScreen";

export const Route = createFileRoute("/reviewer")({
  head: () => ({
    meta: [
      { title: "Reviewer dashboard — CivicSphere NG" },
      { name: "description", content: "Review reports, check result flags and verify the tamper-evident log." },
      { property: "og:title", content: "Reviewer dashboard — CivicSphere NG" },
      { property: "og:description", content: "Review reports, check result flags and verify the tamper-evident log." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: ReviewerScreen,
});
