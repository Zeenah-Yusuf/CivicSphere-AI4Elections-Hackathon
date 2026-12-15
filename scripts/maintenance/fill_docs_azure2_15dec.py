"""Second Azure pass (15 December 2026): architecture, API docs and project README.
Run from the project root:  python scripts/maintenance/fill_docs_azure2_15dec.py   (safe to run twice)"""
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


# 1. API base URL in the two API documents
def base_url(t):
    return t.replace(f"(`{ORACLE}`)", f"(`{AZ}` on the main Azure deployment; `{ORACLE}` on the Oracle backup)")


for f in ["docs/API_CONTRACT.md", "docs/project/API_REFERENCE.md"]:
    edit(f, base_url, "base URL")


# 2. Architecture: diagram, hosting row, deployment notes
def arch(t):
    t = t.replace("UI[Web app<br>Cloudflare Pages]", "UI[Web app<br>Azure VM, Node]")
    t = t.replace("API[FastAPI on Oracle VM<br>behind Caddy]", "API[FastAPI on Azure VM<br>behind Caddy]")
    t = re.sub(r"^\| Hosting \|.*\|$",
               "| Hosting | Web app and API on one Microsoft Azure Ubuntu VM (South Africa North), HTTPS by Caddy, "
               "systemd services; backups: API on an Oracle Cloud VM, web app on Cloudflare Workers and Lovable "
               "| Microsoft Azure, Caddy, Oracle Cloud, DuckDNS, Cloudflare | Lead engineer |", t, flags=re.M)
    t = t.replace(
        "- **Server:** Oracle Cloud Ubuntu VM (4 OCPU, 23 GB RAM), `backend/deploy/` holds the systemd unit, "
        "Caddyfile and setup script.",
        "- **Server:** Microsoft Azure Ubuntu 24.04 VM (Standard D2as_v7: 2 vCPU, 8 GB RAM, 4 GB swap) in South "
        "Africa North; `azure_setup.sh` in the repo root installs everything and sets up the two systemd services "
        "and Caddy (HTTPS). Backup: the Oracle Cloud Ubuntu VM (4 OCPU, 23 GB RAM); `backend/deploy/` holds its "
        "systemd unit, Caddyfile and setup script.")
    t = t.replace(
        "- **Frontend:** static build on Cloudflare Pages.",
        "- **Frontend:** Node server build (`NITRO_PRESET=node-server`) on the same Azure VM, behind Caddy; "
        "backup copies on Cloudflare Workers and Lovable.")
    return t


edit("docs/project/ARCHITECTURE.md", arch, "hosting")


# 3. Project README links
def proj(t):
    t = re.sub(r"^- Web app: \[TO FILL: Cloudflare Pages URL\][ \t]*$",
               f"- Web app (main, Microsoft Azure): {AZ}\n- Web app (backups): {CF} and https://civicsphere-ng.lovable.app",
               t, flags=re.M)
    t = re.sub(r"^- API \(live\): https://civicsphere-ng\.duckdns\.org/v1/health, interactive docs at "
               r"https://civicsphere-ng\.duckdns\.org/docs[ \t]*$",
               f"- API (live): {AZ}/v1/health, interactive docs at {AZ}/docs (backup on Oracle Cloud: {ORACLE}/docs)",
               t, flags=re.M)
    return t


edit("docs/project/PROJECT_README.md", proj, "links")


# 4. Frontend README: add the Node server build used on Azure, under the Cloudflare line
def fe(t):
    if "node-server" in t:
        return t
    lines = t.split("\n")
    i = next((k for k, l in enumerate(lines) if l.startswith("- **Cloudflare Workers** (default build)")), None)
    if i is None:
        notes.append("frontend/README.md: Cloudflare line not found; add the Node server line by hand")
        return t
    lines.insert(i + 1, "- **Node server** (used on Microsoft Azure): `NITRO_PRESET=node-server npm run build`, "
                        "then `node .output/server/index.mjs` behind Caddy; `azure_setup.sh` in the repo root does "
                        "all of this.")
    return "\n".join(lines)


edit("frontend/README.md", fe, "Node server build")

# 5. What is left (printed only)
pat = re.compile(r"duckdns|Oracle|workers\.dev|Cloudflare|TO FILL", re.I)
for f in ["docs/API_CONTRACT.md", "docs/project/API_REFERENCE.md", "docs/project/ARCHITECTURE.md",
          "docs/project/PROJECT_README.md"]:
    p = pathlib.Path(f)
    if p.exists():
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if pat.search(line) and "Azure" not in line and "backup" not in line.lower():
                notes.append(f"check {f}:{i}: {line.strip()[:160]}")

print("Changed:", ", ".join(done) or "nothing")
for n in notes:
    print("-", n)
