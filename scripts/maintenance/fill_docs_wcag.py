"""Writes the 10 December 2026 Lighthouse (PageSpeed Insights) results into the docs.
Run from the backend folder:  python fill_docs_wcag.py   (safe to run twice)"""
import pathlib
import re

D = pathlib.Path("docs/project")
EV = D / "evidence"
done, notes = [], []

TABLE = """| Page (mobile) | Performance | Accessibility | Best Practices | SEO |
|---|---|---|---|---|
| `/` (start) | 100 | 100 | 100 | 92 |
| `/home` | 100 | 100 | 100 | 92 |
| `/ask` | 100 | 100 | 100 | 92 |
| `/unit` | 84 | 100 | 100 | 92 |
| `/report` | 77 | 100 | 100 | 92 |
| `/rumours` | 77 | 100 | 100 | 92 |
| `/receipts` | 78 | 100 | 100 | 92 |
| `/more` | 84 | 100 | 100 | 100 |
| `/reviewer` | 78 | 100 | 100 | 92 |
"""

AUDIT = (
    "**Automated accessibility audit, 10 December 2026.** Google PageSpeed Insights (Lighthouse 13.7.0, "
    "emulated Moto G Power, slow 4G) on the Lovable deployment, nine pages:\n\n"
    + TABLE +
    "\nAccessibility scored 100 on all nine pages and no audit failed. Lighthouse checks only what a machine "
    "can test, so this is not a claim of full WCAG 2.2 AA conformance; its ten manual items (keyboard focus, "
    "tab order, focus traps, labels and roles of custom controls) are covered by the manual checks below. "
    "Performance is lower (77 to 84) on five pages because of one large image (about 1.2 MB of possible "
    "savings) that delays the largest paint to 4.7 to 6.2 s on a slow phone. Evidence: "
    "`evidence/lighthouse_2026-12-10.md`.\n\n"
    "**Manual checks:** keyboard navigation, 200% zoom, display of Hausa, Yoruba and Igbo letters, and "
    "TalkBack on Android. [TO FILL: results]\n\n"
)

# ---- evaluation report, section 7: insert the audit before "Planned, not yet done:"
p = D / "EVALUATION_REPORT.md"
s = p.read_text(encoding="utf-8")
if "Automated accessibility audit, 10 December 2026" not in s:
    anchor = "Planned, not yet done:\n"
    if anchor in s:
        s = s.replace(anchor, AUDIT + anchor, 1)
        p.write_text(s, encoding="utf-8"); done.append("EVALUATION_REPORT.md section 7")
    else:
        notes.append("EVALUATION_REPORT.md: 'Planned, not yet done:' not found; nothing inserted")
# show lines in section 7 that still mention a WCAG/Lighthouse plan, so you can delete them by hand
sec = s.split("## 7.", 1)[-1].split("\n## ", 1)[0]
for line in sec.splitlines():
    if (re.search(r"wcag|lighthouse", line, re.I) and line.lstrip().startswith(("-", "*"))
            and "Automated accessibility audit" not in line):
        notes.append(f"EVALUATION_REPORT.md section 7, check this line: {line.strip()[:110]}")

# ---- other docs: replace a [TO FILL ...] marker on lines about WCAG/Lighthouse/accessibility audit
SHORT = "Lighthouse accessibility 100/100 on all nine pages (10 December 2026); see the evaluation report, section 7"
for name in ["PROJECT_README.md", "SAFETY_AND_LIMITATIONS.md", "MODEL_CARD.md", "METHODOLOGY.md", "DATASHEET.md"]:
    f = D / name
    if not f.exists():
        continue
    lines = f.read_text(encoding="utf-8").split("\n")
    changed = False
    for i, line in enumerate(lines):
        if re.search(r"wcag|lighthouse|accessibility audit", line, re.I) and re.search(r"\[TO (FILL|CONFIRM)[^\]]*\]", line):
            new = re.sub(r"\[TO (FILL|CONFIRM)[^\]]*\]", SHORT, line, count=1)
            notes.append(f"{name}:\n    before: {line.strip()[:110]}\n    after:  {new.strip()[:110]}")
            lines[i] = new; changed = True
    if changed:
        f.write_text("\n".join(lines), encoding="utf-8"); done.append(name)

# ---- evidence file
EV.mkdir(parents=True, exist_ok=True)
e = EV / "lighthouse_2026-12-10.md"
if not e.exists():
    e.write_text(
        "# Lighthouse results, 10 December 2026\n\n"
        "Google PageSpeed Insights, Lighthouse 13.7.0, mobile (emulated Moto G Power, slow 4G), "
        "https://civicsphere-ng.lovable.app, run between 15:33 and 15:46 (UTC+1).\n\n"
        + TABLE +
        "\nAccessibility: no failed audits on any page. Main performance finding on every page: "
        "\"Improve image delivery\", about 1,170 KiB of savings.\n\n"
        "## Report links\n\n(paste the PageSpeed links here)\n",
        encoding="utf-8")
    done.append("evidence/lighthouse_2026-12-10.md")

print("Changed:", ", ".join(done) or "nothing")
for n in notes:
    print("-", n)
