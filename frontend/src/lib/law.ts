// Pure helpers for "Look up the law" (tested in src/test/law.test.ts).

/** Paragraphs of a section, marking those that belong to the part that matched the question. */
export function markMatched(text: string, matched: string): { text: string; matched: boolean }[] {
  const squash = (s: string) => s.replace(/\s+/g, " ").trim();
  const m = squash(matched);
  return text
    .split("\n")
    .filter((p) => p.trim())
    .map((p) => ({ text: p, matched: m.length > 0 && m.includes(squash(p)) }));
}

/** Link to the Act's PDF, opened at the section's page when it is known. Relative URLs use the web app's origin. */
export function pdfLink(pdfUrl: string, page: number | null): string {
  return page ? `${pdfUrl}#page=${page}` : pdfUrl;
}
