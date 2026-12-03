import re

RULES = [
    ("voter", re.compile(r"(polling unit|where.*vote|register|pvc|accredit|what.*bring|how.*vote|accessib|wheelchair)", re.I)),
    ("claim", re.compile(r"(rumou?r|is it true|fake|i heard|they say|forward(ed)? message)", re.I)),
    ("observe", re.compile(r"(report|incident|violence|ballot box|snatch|queue|delay|problem at my)", re.I)),
]


def route(text: str, mode: str = "voter") -> str:
    """Deterministic router. `mode` is the surface the user is on; a rule hit can hand off,
    but anything unmatched stays in the current surface's module. No LLM involved."""
    for name, pattern in RULES:
        if pattern.search(text):
            return name
    return mode
