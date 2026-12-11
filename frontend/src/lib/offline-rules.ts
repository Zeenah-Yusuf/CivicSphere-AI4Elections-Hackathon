// Public shell pages only: no API responses, credentials or OAuth callbacks.
export const OFFLINE_SHELL_PATHS = ["/", "/home", "/ask", "/unit", "/report", "/rumours", "/receipts", "/reviewer", "/settings", "/more", "/demo"] as const;
export function isPreviewHost(hostname: string): boolean {
  const host = hostname.toLowerCase();
  const label = host.split(".")[0] ?? "";
  const platform = [".lovable.app", ".gpt-eng.com", ".gptengineer.run"].some((suffix) => host.endsWith(suffix));
  return (platform && (/^(?:id-preview|preview)(?:-[a-z0-9]+)?--.+$/.test(label) || /^project--.+-dev$/.test(label)))
    || ["lovableproject.com", "lovableproject-dev.com", "beta.lovable.dev"].some((domain) => host === domain || host.endsWith(`.${domain}`));
}