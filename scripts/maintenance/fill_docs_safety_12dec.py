"""Records the 'Call 112' line and the reviewer-queue safety rules in the docs (12 December 2026).
Run from the backend folder:  python scripts/maintenance/fill_docs_safety_12dec.py   (safe to run twice)"""
import pathlib

done, notes = [], []

ROW = ("| Someone is in danger at a polling unit | Voters, observers, reporters | Low to medium | High | "
       "The Report screen shows a tappable line to call 112, Nigeria's national emergency number (the app sends "
       "nothing); intimidation reports always get severity 3 or more; 3 or more open reports from one polling unit "
       "within 2 hours move to the top of the reviewer queue with a cluster label. A reviewer decides every action: "
       "nothing is escalated automatically and no location is shared, because both could be faked or expose "
       "reporters | Medium |")

p = pathlib.Path("docs/project/SAFETY_AND_LIMITATIONS.md")
s = p.read_text(encoding="utf-8")
if "Someone is in danger at a polling unit" in s:
    pass
else:
    lines = s.split("\n")
    idx = next((i for i, l in enumerate(lines) if l.startswith("| Read-aloud not available in every language")), None)
    if idx is None:
        idx = next((i for i, l in enumerate(lines) if l.startswith("| Voice audio retained by a third party")), None)
    if idx is None:
        notes.append("SAFETY_AND_LIMITATIONS.md: risk table row not found; add the danger row by hand")
    else:
        lines.insert(idx + 1, ROW)
        p.write_text("\n".join(lines), encoding="utf-8"); done.append("SAFETY_AND_LIMITATIONS.md (risk row)")

r = pathlib.Path("README.md")
t = r.read_text(encoding="utf-8")
old = "| Observe | 5 | Offline reports with photos (location data removed), receipts, triage |"
new = ("| Observe | 5 | Offline reports with photos (location data removed), receipts, triage; a Call 112 line; "
       "clusters of reports from one polling unit raised for reviewers |")
if old in t:
    r.write_text(t.replace(old, new), encoding="utf-8"); done.append("README.md (Observe row)")
elif "a Call 112 line" not in t:
    notes.append("README.md: Observe row not found; add the 112 line and clusters by hand")

print("Changed:", ", ".join(done) or "nothing")
for n in notes:
    print("-", n)
