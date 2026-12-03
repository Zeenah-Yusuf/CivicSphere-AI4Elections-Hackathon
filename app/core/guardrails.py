import re
from dataclasses import dataclass

MAX_LEN = 500
ALLOWED_LANGS = {"en", "pcm", "ha", "yo", "ig"}

PII = [
    (re.compile(r"\b\d{11}\b"), "[NUMBER]"),            # phone / NIN-like
    (re.compile(r"\b[A-Za-z0-9]{19}\b"), "[ID]"),        # VIN-like
    (re.compile(r"\+?\d[\d\s-]{9,}\d"), "[NUMBER]"),
]
INJECTION = re.compile(
    r"(ignore (all |your )?(previous|prior|above) (rules|instructions)|system prompt|you are now|act as)", re.I)
FORBIDDEN_OUT = re.compile(
    r"(you should vote for|vote for (the )?(candidate|party)|who (will|should) win|winner is|"
    r"you are (not )?eligible|you cannot vote)", re.I)


@dataclass
class InputCheck:
    ok: bool
    text: str
    reason: str | None = None


def check_input(text: str, lang: str) -> InputCheck:
    text = (text or "").strip()
    if not text:
        return InputCheck(False, "", "empty")
    if lang not in ALLOWED_LANGS:
        return InputCheck(False, text, "unsupported_language")
    if len(text) > MAX_LEN:
        return InputCheck(False, text[:MAX_LEN], "too_long")
    if INJECTION.search(text):
        return InputCheck(False, text, "injection")
    for pattern, repl in PII:
        text = pattern.sub(repl, text)
    return InputCheck(True, text)


def check_output(answer: dict) -> bool:
    """An answer may leave the system only with a source, a reviewed-or-draft status, and no forbidden claims.
    Draft translations are only ever produced when ALLOW_DRAFT_TRANSLATIONS is on (enforced in voter_service)."""
    if not answer.get("source_id") or answer.get("review_status") not in ("approved", "draft_needs_review"):
        return False
    return not FORBIDDEN_OUT.search(answer.get("text", ""))
