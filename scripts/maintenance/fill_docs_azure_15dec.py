"""Makes Microsoft Azure the main live address in the repo (15 December 2026).
Oracle Cloud (API) and Cloudflare / Lovable (web app) stay listed as backups.
Also signs docs/project/SAFETY_AND_LIMITATIONS.md (Zeenatudeen Yusuf, Lead Engineer, 15 December 2026).
Run from the project root:  python scripts/maintenance/fill_docs_azure_15dec.py   (safe to run twice)
Then regenerate the QR codes:  python scripts/maintenance/make_qr.py  (or wherever make_qr.py is saved)"""
import pathlib
import re

AZ = "https://civicsphere-ng.southafricanorth.cloudapp.azure.com"
ORACLE = "https://civicsphere-ng.duckdns.org"
CF = "https://civicsphere-ng.nexus-safesphere.workers.dev"
done, notes = [], []


def edit(path, fn, label):
    p = pathlib.Path(path)
    if not p.exists():
        notes.append(f"{path}: not found, skipped")
        return
    old = p.read_text(encoding="utf-8")
    new = fn(old)
    if new != old:
        p.write_text(new, encoding="utf-8")
        done.append(f"{path} ({label})")


# 1. README Live table
def readme(t):
    t = re.sub(r"^\| Web app \(Azure\) \|.*\|$", f"| Web app (Microsoft Azure, main) | {AZ} |", t, flags=re.M)
    t = re.sub(r"^\| Web app \(Microsoft Azure, main\) \|.*\|$", f"| Web app (Microsoft Azure, main) | {AZ} |", t, flags=re.M)
    t = re.sub(r"^\| Web app \(Cloudflare, backup\) \|.*\|$", f"| Web app (Cloudflare, backup) | {CF} |", t, flags=re.M)
    if f"{AZ}/docs" not in t:
        t = re.sub(r"^\| API and its documentation \|.*\|$",
                   f"| API and its documentation | {AZ}/docs |\n| API (Oracle Cloud, backup) | {ORACLE}/docs |",
                   t, count=1, flags=re.M)
    return t


edit("README.md", readme, "Live table")

# 2. QR script: fill in the Azure address wherever make_qr.py is saved
for q in [pathlib.Path("make_qr.py"), pathlib.Path("scripts/maintenance/make_qr.py")]:
    if q.exists():
        edit(str(q), lambda t: t.replace('("Microsoft Azure", ""),   # fill in when deployed',
                                         f'("Microsoft Azure", "{AZ}"),'), "Azure link")

# 3. Hosting sentences anywhere in docs/ and the frontend README
OLD_HOST = "Oracle Cloud hosts the API; Cloudflare hosts the web app"
NEW_HOST = ("Microsoft Azure hosts the web app and API (one virtual machine in South Africa North); "
            "Oracle Cloud (API) and Cloudflare (web app) run backup copies")
files = list(pathlib.Path("docs").rglob("*.md")) + [pathlib.Path("frontend/README.md"), pathlib.Path("README.md")]
for f in files:
    if f.exists():
        edit(str(f), lambda t: t.replace(OLD_HOST, NEW_HOST), "hosting line")

# 4. Sign the safety statement
SIGN = "Signed: Zeenatudeen Yusuf, Lead Engineer, on behalf of team Nexus SafeSphere, 15 December 2026"
edit("docs/project/SAFETY_AND_LIMITATIONS.md",
     lambda t: re.sub(r"^Signed: \[TO FILL: team representative\], \[TO FILL: date\]\s*$", SIGN, t, flags=re.M),
     "signed")
for f in pathlib.Path("docs").rglob("SAFETY_AND_LIMITATIONS.md"):
    for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if "[TO FILL" in line or "[TO CONFIRM" in line:
            notes.append(f"still open {f}:{i}: {line.strip()[:140]}")

# 5. Lines still worth a look by hand (printed, not changed)
pat = re.compile(r"duckdns|Oracle|workers\.dev|Cloudflare|hosted on|deployed on", re.I)
for f in files:
    if not f.exists():
        continue
    for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if pat.search(line) and "Azure" not in line and "backup" not in line.lower():
            notes.append(f"check {f}:{i}: {line.strip()[:140]}")

print("Changed:", ", ".join(done) or "nothing")
for n in notes:
    print("-", n)
