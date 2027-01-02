"""Deterministic router and page suggestions. No LLM involved.

route(): which module handles the text (voter answer, rumour check or incident report).
suggest_page(): which app screen to offer the user next, so voice users are taken to the right place.
Rules cover English, Pidgin, Hausa, Yoruba and Igbo, plus common speech-to-text spellings (cue, Q)."""
import re
import unicodedata

_I = re.I | re.U


def _plain(t: str) -> str:
    """Lower case without tone marks or dots under letters, so 'ìlà gígùn' also matches 'ila gigun'.
    Hausa hooked letters are mapped to plain ones (ɓ→b, ɗ→d, ƙ→k, ƴ→y)."""
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return t.translate(str.maketrans("ɓɗƙƴ’‘", "bdky''"))


class _rx:
    """Matches a text with or without tone marks and hooked letters."""

    def __init__(self, *parts: str):
        self.full = re.compile("|".join(f"(?:{unicodedata.normalize('NFC', p)})" for p in parts), _I)
        self.plain = re.compile("|".join(f"(?:{_plain(p)})" for p in parts), _I)

    def search(self, text: str):
        return self.full.search(unicodedata.normalize("NFC", text)) or self.plain.search(_plain(text))


# Something happening at a voting place: offer the Report screen.
REPORT = _rx(
    r"\breport\b", r"incident", r"violen", r"ballot box", r"snatch", r"\bthugs?\b", r"\bfight", r"attack",
    r"(long|big|large|crazy) (queue|cue|line|q)\b", r"\bqueue\b", r"\bcue\b", r"crowd",
    r"\bdelay", r"\b(not|never|no) (yet )?(start|open|come|arrive)", r"start(ed)? late", r"came late", r"no (official|materials?|ink|ballot)",
    r"vote[- ]?buy", r"buy(ing)? votes?", r"\bbrib", r"intimidat", r"harass", r"threat",
    r"no ramp", r"(can ?not|can't|cannot|no fit) (enter|get in|reach|climb)", r"only (stairs|steps)",
    r"bvas (is )?(not working|broke|spoil|fail|down)", r"machine (don )?(spoil|no dey work|not working)",
    r"problem at my", r"something (is )?wrong at",
    # Pidgin
    r"wahala", r"dem dey fight", r"line (too )?long", r"dem dey buy vote", r"dem never (start|come)",
    # Hausa
    r"rahoto", r"dogon layi", r"layi ya (yi )?tsawo", r"tashin hankali", r"rikici", r"'?yan daba",
    r"sayen ƙuri'?a", r"sayen kuri'?a", r"ba a fara ba",
    # Yoruba
    r"fi ẹ̀?sùn", r"ìlà (gígùn|gùn)", r"ila gigun", r"ìjà", r"jàǹdùkú", r"janduku", r"rírà ìbò", r"ra ìbò",
    r"wọn kò (tíì )?bẹ̀rẹ̀",
    # Igbo
    r"kọọ akụkọ", r"kpesa", r"ahịrị (dị )?ogologo", r"ogologo ahịrị", r"ọgba aghara",
    r"\bọgụ\b", r"ndị omekome", r"ịzụta vootu", r"zụta vootu",
)

# A claim someone heard: offer the Rumours screen.
RUMOUR = _rx(
    r"rumou?r", r"is it true", r"\bfake\b", r"\bi heard\b", r"they (say|said)", r"forward(ed)? message",
    r"whatsapp", r"broadcast", r"going round", r"trending",
    # Pidgin
    r"na true", r"i hear say", r"dem (talk|dey talk|dey yarn|yarn) say",
    # Hausa
    r"jita-?jita", r"gaskiya ne", r"na ji (cewa|an ce)", r"labarin ƙarya", r"labarin karya", r"ana cewa",
    # Yoruba
    r"àhesọ", r"ahesọ", r"ahoso", r"ṣé òótọ́ ni", r"se ooto ni", r"mo gbọ́ pé", r"mo gbo pe", r"ìròyìn èké",
    # Igbo
    r"asịrị", r"asiri", r"ọ bụ eziokwu", r"o bu eziokwu", r"anụrụ m na", r"akụkọ ụgha",
)

# Finding where to vote: offer the "My place to vote" screen.
UNIT = _rx(
    r"polling (unit|station|booth|centre|center)", r"where (do|can|will|should|shall) i vote", r"place to vote",
    r"where i (go|fit) vote",
    r"rumfar? zaɓe", r"rumfar? zabe", r"ina zan (yi|je) ", r"ibùdó ìdìbò", r"ibudo idibo", r"ibo ni mo ti",
    r"ebe (a na-atụ|m ga-atụ|ị ga-atụ) vootu",
)

# Following up on a report already sent: offer Track my report.
TRACK = _rx(r"rcpt-", r"receipt", r"track my report", r"my report", r"rasit", r"ìwé-?ẹ̀rí", r"risiti")

# Single words or short phrases a user says when choosing an action in the Help me flow.
ACTION_WORDS = {
    "unit": _rx(r"place to vote", r"polling", r"rumfa", r"ibùdó", r"ibudo", r"ebe a na-atụ vootu"),
    "ask": _rx(r"\bask\b", r"question", r"tambaya", r"ìbéèrè", r"ibeere", r"ajụjụ"),
}

# Answers that point to a screen in the app.
FAQ_PAGE = {"CS-001": "unit", "CS-002": "unit"}

REPORT_CATEGORY = [
    ("queue_management", _rx(r"queue", r"\bcue\b", r"\bline\b", r"crowd", r"layi", r"ìlà", r"ila gigun", r"ahịrị")),
    ("intimidation", _rx(r"violen", r"thug", r"fight", r"attack", r"intimidat", r"harass", r"threat", r"snatch",
                         r"buy", r"brib", r"tashin hankali", r"rikici", r"daba", r"sayen", r"ìjà", r"jàǹdùkú",
                         r"janduku", r"rírà", r"ọgba aghara", r"omekome", r"zụta")),
    ("accessibility_barrier", _rx(r"ramp", r"wheelchair", r"stairs", r"steps", r"can ?not enter", r"can't enter",
                                  r"no fit enter", r"blind", r"deaf", r"elderly", r"old (man|woman|people)")),
    ("equipment_failure", _rx(r"bvas", r"machine", r"device", r"na'ura", r"ẹ̀rọ", r"igwe")),
    ("logistics_delay", _rx(r"delay", r"late", r"not (yet )?start", r"never (start|come)", r"no (official|materials?|ink|ballot)",
                            r"ba a fara ba", r"bẹ̀rẹ̀")),
]


def route(text: str, mode: str = "voter") -> str:
    """Report and rumour signals win over voter keywords, so 'long queue at my polling unit'
    goes to the Report screen instead of a voting answer. Anything unmatched stays in `mode`."""
    if TRACK.search(text):
        return mode
    if REPORT.search(text):
        return "observe"
    if RUMOUR.search(text):
        return "claim"
    return mode


def report_category(text: str) -> str | None:
    for cat, rx in REPORT_CATEGORY:
        if rx.search(text):
            return cat
    return None


def suggest_page(text: str, status: str | None = None, module: str | None = None,
                 source_id: str | None = None) -> dict | None:
    """Returns {"page": ..., "category": ...} or None. Pages: unit, report, rumours, track, ask.
    The app must show this as a button and only move after the user taps it."""
    if module == "observe":
        return {"page": "report", "category": report_category(text)}
    if module == "claim":
        return {"page": "rumours", "category": None}
    if TRACK.search(text):
        return {"page": "track", "category": None}
    if REPORT.search(text):
        return {"page": "report", "category": report_category(text)}
    if RUMOUR.search(text):
        return {"page": "rumours", "category": None}
    if status == "answered" and source_id in FAQ_PAGE:
        return {"page": FAQ_PAGE[source_id], "category": None}
    if UNIT.search(text) and status != "answered":
        return {"page": "unit", "category": None}
    for page, rx in ACTION_WORDS.items():
        if rx.search(text) and len(text.split()) <= 4:
            return {"page": page, "category": None}
    return None


# First words that make a message a question rather than a report, in the five languages.
QUESTION_WORDS = {
    "is", "are", "am", "can", "could", "do", "does", "did", "what", "when", "where", "who", "why", "how", "will",
    "would", "should", "may", "must", "which",                                  # English
    "wetin", "abeg", "na", "e", "dem", "i", "person",                          # Pidgin (with a question mark below)
    "shin", "me", "menene", "yaya", "ina", "wane", "wace", "ko",               # Hausa
    "ṣé", "se", "ṣe", "kí", "ki", "kíni", "kini", "báwo", "bawo", "níbo", "nibo", "ta",  # Yoruba
    "kedu", "gịnị", "gini", "ebee", "olee", "ole", "onye", "ọ", "o",          # Igbo
}
PIDGIN_STARTS = {"abeg", "na", "e", "dem", "i", "person"}


def looks_like_question(text: str) -> bool:
    """True for 'Is vote buying legal?' or 'wetin happen if...'; False for 'Dem dey buy vote for my area now now'.
    Pidgin statements often start like questions ('Dem dey...'), so those need a question mark."""
    t = text.strip().lower()
    if t.endswith("?"):
        return True
    first = t.split()[0].strip(",.!:;") if t.split() else ""
    return first in QUESTION_WORDS and first not in PIDGIN_STARTS
