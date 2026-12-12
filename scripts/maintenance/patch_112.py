"""Adds a 'Call 112' line to the Report screen, in all five languages. 112 is Nigeria's national
emergency number (police, ambulance, fire). Tapping it opens the phone dialer; the app sends nothing.
Run from the backend folder:  python scripts/maintenance/patch_112.py   (safe to run twice)"""
import pathlib
import sys

F = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "frontend")
i18n = F / "src/lib/i18n.ts"
screen = F / "src/components/report/ReportScreen.tsx"

TEXT = {
    "en": "In danger right now? Call 112 for police, ambulance or fire.",
    "pcm": "You dey for danger now? Call 112 for police, ambulance or fire service.",
    "ha": "Kana cikin haɗari yanzu? Kira 112 don ’yan sanda, motar asibiti ko ’yan kwana-kwana.",
    "yo": "Ṣé o wà nínú ewu báyìí? Pe 112 fún ọlọ́pàá, ọkọ̀ aláìsàn tàbí panápaná.",
    "ig": "Ị nọ n’ihe egwu ugbu a? Kpọọ 112 maka ndị uwe ojii, ụgbọ ndị ọrịa ma ọ bụ ndị na-emenyụ ọkụ.",
}
STARTS = {"en": "const en = {", "pcm": "const pcm: Dict = {", "ha": "const ha: Dict = {",
          "yo": "const yo: Dict = {", "ig": "const ig: Dict = {"}

s = i18n.read_text(encoding="utf-8")
if "emergency112:" in s:
    print("i18n: already has emergency112")
else:
    order = sorted(STARTS, key=lambda k: s.index(STARTS[k]))
    # insert from the last dictionary backwards so earlier positions stay valid
    for lang in reversed(order):
        start = s.index(STARTS[lang])
        nxt = min([s.index(STARTS[o]) for o in order if s.index(STARTS[o]) > start] + [len(s)])
        pos = s.find("\n  noIdentity:", start, nxt)
        if pos < 0:
            sys.exit(f"noIdentity not found in the {lang} dictionary; nothing changed")
        eol = s.index("\n", pos + 1)
        s = s[:eol] + f'\n  emergency112: "{TEXT[lang]}",' + s[eol:]
    i18n.write_text(s, encoding="utf-8")
    print("i18n: added emergency112 in en, pcm, ha, yo, ig")

r = screen.read_text(encoding="utf-8")
anchor = '<EyeOff aria-hidden className="mt-0.5 size-6 shrink-0" />{t("noIdentity")}\n      </p>\n'
if "tel:112" in r:
    print("ReportScreen: already has the 112 line")
elif anchor not in r:
    sys.exit("ReportScreen: anchor not found; nothing changed there")
else:
    line = ('\n      <a href="tel:112" className="flex min-h-12 items-start gap-3 rounded-xl border-2 border-primary p-4 font-bold text-primary underline-offset-4 hover:underline">\n'
            '        <ShieldAlert aria-hidden className="mt-0.5 size-6 shrink-0" />{t("emergency112")}\n'
            '      </a>\n')
    r = r.replace(anchor, anchor + line, 1)
    screen.write_text(r, encoding="utf-8")
    print("ReportScreen: added the 112 line under the anonymity notice")
