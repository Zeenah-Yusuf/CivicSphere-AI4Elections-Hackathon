"""Guesses the language of a question so the answer comes back in the language the person used,
even when the app is set to another language. Simple word and letter rules; no AI model.
Returns one of en, pcm, ha, yo, ig, or None when unsure (then the app's language is used)."""
import re
import unicodedata

WORDS = {
    "pcm": ["dey", "wetin", "abeg", "una", "wey", "fit", "dem", "na", "dis", "comot", "sabi", "wahala", "how i go",
            "wia", "wey dem", "make i", "e don", "don", "go vote", "i wan", "no be", "abi", "oya", "sef", "pikin", "ehn"],
    "ha": ["zan", "zabe", "zaɓe", "ina", "yaya", "kuri'a", "ƙuri'a", "rumfa", "rumfar", "shin", "menene", "wane",
           "yaushe", "ne", "ce", "da", "ba", "kuma", "domin", "akwai", "gaskiya", "katin", "zaben", "zaɓen",
           "mutum", "iya", "yin", "nawa", "sai", "kada", "wani", "inda", "za a", "masu"],
    "yo": ["ni", "mo", "ti", "bawo", "báwo", "nibo", "níbo", "dibo", "dìbò", "idibo", "ìdìbò", "se", "ṣé", "ki", "kí",
           "won", "wọn", "kini", "kíni", "nigba", "nígbà", "eyi", "èyí", "mi", "ibo", "le", "lè", "ma", "máa", "fun",
           "fún", "pelu", "pẹ̀lú", "ojo", "ọjọ́", "kaadi", "káàdì", "olodibo", "olùdìbò", "ìgbà", "igba"],
    "ig": ["vootu", "kedu", "ebee", "nwere", "ntuli", "aka", "ka m", "m ga", "ga-", "gi", "gị", "anyi", "anyị",
           "onye", "ọ bụ", "o bu", "ebe", "mgbe", "ike", "ịtụ", "itu", "atụ", "tụọ", "tuo", "kaadị", "kaadi",
           "biko", "nke", "na-", "ihe", "ụbọchị", "ubochi", "eme", "kwesịrị", "m nwere"],
}
LETTERS = {"ha": "ɓɗƙƴ", "yo": "ẹṣ", "ig": "ịụṅ"}
EN = ["where", "what", "how", "when", "can", "the", "vote", "voting", "polling", "unit", "my", "do", "is", "who",
      "should", "need", "bring", "register", "card", "election", "i", "a", "to", "for", "of", "in", "and", "you"]


def _tokens(t: str) -> list[str]:
    return re.findall(r"[\w'’-]+", t.lower())


PCM = ["dey", "wetin", "abeg", "una", "wey", "fit", "dem", "dis", "comot", "sabi", "wahala", "wen", "dy",
       "gree", "don", "abi", "oya", "sef", "pikin", "ehn", "wia", "naim", "dat", "carry am", "no get", "na which", "i go", "go count", "i be", "i never",
       "go win", "go announce", "how i go", "make i", "i no", "e no", "na im"]
TONE = set("\u0300\u0301")  # grave and acute accents, used in written Yoruba


def detect_language(text: str) -> str | None:
    t = unicodedata.normalize("NFC", (text or "").lower())
    if not t.strip():
        return None
    toks = _tokens(t)
    joined = " " + " ".join(toks) + " "
    en = sum(toks.count(w) for w in EN)
    # 1. letters that only one of our languages uses
    if any(c in t for c in "ɓɗƙƴ"):
        return "ha"
    yo_l = sum(t.count(c) for c in "ẹṣ") + sum(1 for c in unicodedata.normalize("NFD", t) if c in TONE)
    ig_l = sum(t.count(c) for c in "ịụṅ")
    if ig_l and ig_l >= yo_l / 3:
        return "ig"
    if yo_l >= 2:
        return "yo"
    # 2. word lists
    score = {k: 0.0 for k in WORDS}
    for lang, words in WORDS.items():
        for w in words:
            if " " in w or w.endswith("-"):
                score[lang] += 1.5 * joined.count(" " + w)
            else:
                score[lang] += toks.count(w)
    pcm = sum(1.5 * joined.count(" " + w + " ") for w in PCM)
    best = max(("ha", "yo", "ig"), key=lambda k: score[k])
    if score[best] >= 2 and score[best] > en * 0.6 and score[best] > pcm:
        return best
    if pcm >= 1.5:
        return "pcm"
    if en >= 2:
        return "en"
    return None


def pick_language(text: str, requested: str) -> str:
    """Use the detected language when it is clear; otherwise keep the language the app asked for."""
    got = detect_language(text)
    return got or requested
