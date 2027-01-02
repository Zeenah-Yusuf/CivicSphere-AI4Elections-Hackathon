"""Copies the reviewers' translations of the "Look up the law" labels into the web app.
Usage (from the project root):  python scripts/maintenance/apply_law_labels.py path/to/CivicSphere_NG_law_page_labels.xlsx
Only filled cells are used; an empty cell keeps the English label (the app falls back to English).
Then rebuild and redeploy the web app."""
import json
import pathlib
import re
import sys

from openpyxl import load_workbook

UI = pathlib.Path("frontend/src/lib/ui-messages.ts")
SHEETS = {"Pidgin": "pcm", "Hausa": "ha", "Yoruba": "yo", "Igbo": "ig"}


def main(path):
    wb = load_workbook(path, data_only=True)
    src = UI.read_text(encoding="utf-8")
    start, end = src.index("const lawMessages = {"), src.index("} as const;\ntype LawMessageKey")
    block = src[start:end]
    en = dict(re.findall(r'^    (\w+): "(.*)",$', block.split("\n  },", 1)[0], re.M))
    out = {"en": en}
    for ws in wb.worksheets:
        lang = next((v for k, v in SHEETS.items() if ws.title.startswith(k)), None)
        if not lang:
            continue
        got = {}
        for key, _en, tr, *_ in ws.iter_rows(min_row=6, values_only=True):
            if key in en and tr and str(tr).strip():
                got[key] = re.sub(r"\s+", " ", str(tr)).strip()
        out[lang] = got
        missing = [k for k in en if k not in got]
        print(f"{lang}: {len(got)} of {len(en)} labels" + (f" (English kept for: {', '.join(missing)})" if missing else ""))
    lines = ["const lawMessages = {"]
    for lang, msgs in out.items():
        lines.append(f"  {lang}: {{")
        lines += [f"    {k}: {json.dumps(v, ensure_ascii=False)}," for k, v in msgs.items()]
        lines.append("  },")
    UI.write_text(src[:start] + "\n".join(lines) + "\n" + src[end:], encoding="utf-8")
    print(f"updated {UI}. Next: cd frontend && npm test, then rebuild and redeploy")


if __name__ == "__main__":
    main(sys.argv[1])
