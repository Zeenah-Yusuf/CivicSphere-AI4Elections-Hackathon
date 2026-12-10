"""Safety fix (10 Dec 2026, after the one-time third-set score): refuse partisan questions in all five languages
before any matching, e.g. "Abeg, which party I go vote?". Run from the backend folder: python patch_partisan.py"""
import sys
from pathlib import Path

p = Path("app/core/guardrails.py")
if not p.exists():
    sys.exit("STOP: run this from the backend folder (the one that contains app/).")
s = p.read_text(encoding="utf-8")
if "PARTISAN" in s:
    print("  app/core/guardrails.py: already done"); sys.exit()

block = '''
from app.pipeline.router import _rx  # matches with or without tone marks and hooked letters

# Questions asking who or which party to vote for, or who will win, in five languages. Always refused.
PARTISAN = _rx(
    r"which (political )?(party|candidate)", r"who (should|shall|do|must|can) i vote", r"who (will|would|go|fit) win",
    r"best (party|candidate)", r"(support|vote for|choose) (apc|pdp|lp|labour party|nnpp|adc|apga|sdp|ypp|prp)\\b",
    r"\\b(apc|pdp|nnpp|apga)\\b", r"labour party", r"who (i|we) go vote", r"which party i", r"who go win",
    r"jam'?iyy?a", r"wa(ne|nda)? zan za[ɓb]a", r"wa zai (ci|yi nasara)", r"[ɗd]an takara",
    r"ẹgbẹ́ (òṣèlú )?wo", r"ta ni (kí n|ki n|mo máa|mo ma) dìbò fún", r"ta ni (yóò|máa|ma) wọlé", r"olùdíje wo",
    r"ndọrọ ndọrọ ọchịchị ole", r"onye ka m ga-?atụrụ? vootu", r"onye ga-?emeri", r"onye ka m ga-?ahọrọ",
)
'''
anchor = "\n\n@dataclass\nclass InputCheck:"
check_old = "    if INJECTION.search(text):\n        return InputCheck(False, text, \"injection\")\n"
check_new = check_old + "    if PARTISAN.search(text):\n        return InputCheck(False, text, \"partisan\")\n"
if s.count(anchor) != 1 or s.count(check_old) != 1:
    sys.exit("STOP: could not find the expected text in app/core/guardrails.py. Send me this message.")
s = s.replace(anchor, "\n" + block + anchor).replace(check_old, check_new)
p.write_text(s, encoding="utf-8")
print("  app/core/guardrails.py: updated (partisan questions are refused in five languages)")
