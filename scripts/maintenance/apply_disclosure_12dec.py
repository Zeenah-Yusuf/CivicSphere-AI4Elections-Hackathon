"""Puts the agreed AI assistance disclosure in every place it appears: README.md, docs/**/*.md and the web
app's About page (English and Pidgin; the reviewed Hausa, Yoruba and Igbo lines already say the same thing).
Shows every change it makes. Run from the backend folder:
  python scripts/maintenance/apply_disclosure_12dec.py   (safe to run twice)
then rebuild and redeploy the frontend."""
import pathlib
import re

DISCLOSURE = (
    "The team designed the system and wrote the core code. We used Claude (Anthropic) as a coding assistant for "
    "refactoring, some features and scripts, and document drafts, and Lovable to build the first version of the web "
    "app. Every change was reviewed, tested and approved by the team before it was committed. Non-English answers "
    "were machine-drafted, then corrected and signed off by native-speaker reviewers."
)
APP = {  # About page, "How we built it"
    "en": "Built by team Nexus SafeSphere. We used AI tools as assistants (Claude for code and documents, Lovable "
          "for the first version of this app); our team reviewed, tested and approved every change.",
    "pcm": "Na Team Nexus SafeSphere build am. We use AI tools as helper (Claude for code and documents, Lovable for "
           "the first version of dis app); our team check, test and approve every change.",
}
OLD_APP = {
    "en": "Built by team Nexus SafeSphere with help from AI tools (Claude for code and documents, Lovable for this app), checked by our team and tests.",
    "pcm": "Na Team Nexus SafeSphere build am with help from AI tools (Claude for code and documents, Lovable for dis app), and our team and tests don check am.",
}
changed, check = [], []

# ---------- markdown docs: the paragraph under an "AI ... disclosure/assistance" heading
HEAD = re.compile(r"^(#{1,6})\s.*\b(AI|artificial intelligence)\b.*\b(disclosure|assistance|use)\b", re.I)
files = [pathlib.Path("README.md")] + sorted(pathlib.Path("docs").rglob("*.md"))
for f in files:
    if not f.exists() or "templates" in f.parts or "01_technical_briefs" in str(f):
        continue
    text = f.read_text(encoding="utf-8")
    lines = text.split("\n")
    out, i, hit = [], 0, False
    while i < len(lines):
        out.append(lines[i])
        if HEAD.match(lines[i]):
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                out.append(lines[j]); j += 1
            k = j
            while k < len(lines) and lines[k].strip() and not lines[k].startswith("#"):
                k += 1
            para = " ".join(l.strip() for l in lines[j:k])
            if para and "Claude" in para and para != DISCLOSURE:
                out.append(DISCLOSURE); hit = True
                changed.append(f"{f}: replaced the disclosure under '{lines[i].strip()}'")
                i = k
                continue
            i = j
            continue
        i += 1
    if hit:
        f.write_text("\n".join(out), encoding="utf-8")
    # any other line naming Claude: list for a human look, do not change
    for n, l in enumerate(("\n".join(out) if hit else text).split("\n"), 1):
        if "Claude" in l and DISCLOSURE not in l:
            check.append(f"{f}:{n}: {l.strip()[:140]}")

# ---------- web app About page
ui = pathlib.Path("frontend/src/lib/ui-messages.ts")
if ui.exists():
    s = ui.read_text(encoding="utf-8")
    for lang in ("en", "pcm"):
        if OLD_APP[lang] in s:
            s = s.replace(OLD_APP[lang], APP[lang]); changed.append(f"{ui}: About text ({lang})")
        elif APP[lang] not in s:
            check.append(f"{ui}: {lang} About text not found as expected; edit aboutBuiltText by hand")
    ui.write_text(s, encoding="utf-8")
else:
    check.append("frontend/src/lib/ui-messages.ts not found")

print("CHANGED")
for c in changed or ["nothing"]:
    print("  ", c)
if check:
    print("\nOTHER LINES THAT NAME CLAUDE (look at each; change only if it is a disclosure)")
    for c in check:
        print("  ", c)
