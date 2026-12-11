import { createFileRoute } from "@tanstack/react-router";
import { UnitScreen } from "@/components/unit/UnitScreen";

export const Route = createFileRoute("/unit")({
  head: () => ({
    meta: [
      { title: "My polling unit — CivicSphere NG" },
      { name: "description", content: "Find your polling unit and see notices for it (simulated data)." },
      { property: "og:title", content: "My polling unit — CivicSphere NG" },
      { property: "og:description", content: "Find your polling unit and see notices for it (simulated data)." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: UnitScreen,
});
