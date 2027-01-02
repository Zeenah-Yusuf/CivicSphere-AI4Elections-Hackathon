"""Splits the Electoral Act 2026 (text layer, margin notes cropped) into numbered sections."""
import json, re, sys
T = open(sys.argv[1], encoding="utf-8").read().split("\n")
TA = open(sys.argv[2], encoding="utf-8").read().replace("\f", "\n").split("\n")  # uncropped, for titles
# 1. titles from the Arrangement of Sections (ends at "A Bill")
a = next(i for i, l in enumerate(TA) if "Arrangement of Sections" in l)
b = next(i for i in range(a, len(TA)) if TA[i].strip() == "A Bill")
titles, parts, part, last = {}, {}, None, None
for l in TA[a:b]:
    s = l.strip()
    if not s or s in ("Section:", "\f") or s.startswith("ELECTORAL ACT"):
        continue
    m = re.match(r"^PART\s+([IVXLC]+)\s*[—-]\s*(.+)$", s)
    if m:
        part = f"Part {m.group(1)}: {m.group(2).strip()}"; last = "part"; continue
    m = re.match(r"^(\d{1,3})\.\s+(.+)$", s)
    if m and int(m.group(1)) == len(titles) + 1:
        n = int(m.group(1)); titles[n] = m.group(2).strip(); parts[n] = part; last = n; continue
    if re.match(r"^Schedules?$", s, re.I):
        last = None; continue
    if last == "part" and s.isupper():
        part += " " + s
    elif isinstance(last, int):
        titles[last] += " " + s
N = len(titles)
# 2. body: from "ENACTED" to the first schedule heading after section N
start = next(i for i in range(len(T)) if T[i].strip().startswith("ENACTED"))
secs, cur, pages = {}, None, {}
page = sum(1 for x in T[:start + 1] if x == "\f") + 1
for l in T[start + 1:]:
    if l == "\f":
        page += 1; continue
    s = l.strip()
    if re.fullmatch(r"\d{1,3}", s):       # page breaks, page numbers
        continue
    if cur == N and re.match(r"^(FIRST|SECOND|THIRD|FOURTH|FIFTH)\s+SCHEDULE|^SCHEDULES?\b", s):
        break
    if re.match(r"^PART\s+[IVXLC]+\s*[—-]", s) or (s.isupper() and len(s) > 8 and not re.match(r"^\(", s)):
        continue                                          # part headings and their wrapped lines
    m = re.match(r"^(\d{1,3})\.\s*(.*)$", s)
    if m and int(m.group(1)) == (cur or 0) + 1:
        cur = int(m.group(1)); secs[cur] = [m.group(2)]; pages[cur] = page; continue
    if cur:
        secs[cur].append(s)

SUB = re.compile(r"^\((\d+|[a-z]{1,4})\)")
def paras(lines):
    out, p = [], []
    for s in lines:
        if not s:
            continue
        if (SUB.match(s) or s.startswith("Provided")) and p:
            out.append(" ".join(p)); p = []
        p.append(s)
    if p: out.append(" ".join(p))
    return [re.sub(r"\s+", " ", x).strip() for x in out]

def tc(p):
    return re.sub(r"^(Part [IVXLC]+: )(.*)$", lambda m: m.group(1) + m.group(2).capitalize(), p) if p else p
rows = [dict(doc="Electoral Act 2026", section=n, title=titles[n], part=tc(parts[n]), page=pages.get(n),
             text="\n".join(paras(secs.get(n, [])))) for n in range(1, N + 1)]
json.dump(rows, open("act_sections.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
empty = [r["section"] for r in rows if len(r["text"].split()) < 5]
print(N, "sections; found in body:", len(secs), "; near-empty:", empty)
