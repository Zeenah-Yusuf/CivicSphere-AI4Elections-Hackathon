"""Fills the manual accessibility checks marker in EVALUATION_REPORT.md section 7.
Run from the backend folder:  python fill_docs_manual.py   (safe to run twice)"""
import pathlib

p = pathlib.Path("docs/project/EVALUATION_REPORT.md")
s = p.read_text(encoding="utf-8")
old = "TalkBack on Android. [TO FILL: results]"
new = ("TalkBack on Android, done by the team on 10 December 2026. Keyboard: on Ask and Report every control "
       "could be reached with Tab, focus was visible and nothing trapped it. 200% zoom: nothing was cut off or "
       "overlapping. Letters: Hausa, Yoruba and Igbo letters (ɓ, ɗ, ẹ, ọ, ṣ, ụ, ị) displayed correctly. "
       "TalkBack: buttons were read out with their names. No problems were found. These were checks by the "
       "team, not testing with disabled users, which is a next step.")
if old in s:
    p.write_text(s.replace(old, new, 1), encoding="utf-8")
    print("Manual checks filled in.")
elif new in s:
    print("Already filled in; nothing changed.")
else:
    print("Marker not found. Run fill_docs_wcag.py first.")
