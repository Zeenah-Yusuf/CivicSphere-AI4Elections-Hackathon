import { createFileRoute } from "@tanstack/react-router";
import { DemoScreen } from "@/components/demo/DemoScreen";

export const Route = createFileRoute("/demo")({
  head: () => ({ meta: [
    { title: "Live cross-module demo — CivicSphere NG" },
    { name: "description", content: "Follow a simulated voting place, rumour, anonymous report and reviewer decisions using the live CivicSphere NG service." },
    { property: "og:title", content: "Live cross-module demo — CivicSphere NG" },
    { property: "og:description", content: "Follow a rumour and report through the shared review queue and check the live advisory and receipt updates." },
    { property: "og:type", content: "website" },
    { name: "twitter:card", content: "summary" },
    { name: "robots", content: "noindex" },
  ] }),
  component: DemoScreen,
});