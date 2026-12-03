# CivicSphere NG: restore on a new PC (step by step)

Written 2 Dec 2026. Follow the steps in order. Total time: about 60 to 90 minutes, mostly downloads.
Deadline reminder: prototype due **13 Dec 2026** per the official rules and onboarding guide (the repo README says 22 Dec; confirm with the organisers).

## 0. What is safe and what is lost

| Thing | Status |
|---|---|
| All backend code (this folder) | Restored from this zip |
| Database content (units, results, claims, reports, corpus, evidence log) | **Still in your Neon cloud database.** Nothing to restore, just reconnect |
| Neon, Cloudflare, GitHub, Lovable, DuckDNS, Oracle accounts | Safe online; log in with your saved details |
| The `.env` file (secrets) | Lost with the laptop. Rebuild it in step 6 |
| Your SSH private key for the Oracle VM (`C:\Users\zeena\.ssh\id_ed25519`) | **Was on the old laptop. See step 12** |
| Organiser synthetic data files (`data/synthetic/*`) | Regenerated in step 8 (needed only for seeding and evaluation scripts) |
| Downloaded AI models (bge-m3, about 2.3 GB) | Re-downloaded automatically on first run |
| `models/triage.joblib`, `review/` workbooks, `data/ui_messages.json` | Recreated by scripts (steps 9 and 15) |

## 1. Install the tools (about 15 minutes)

1. **Python 3.10, 3.11 or 3.12** from python.org. On the first installer screen tick **"Add python.exe to PATH"**. Avoid 3.13 for now.
2. **Git** from git-scm.com (all defaults).
3. **Visual Studio Code** from code.visualstudio.com, then install its **Python** extension.
4. Optional, only for voice features later: **ffmpeg** (`winget install Gyan.FFmpeg` in PowerShell).
5. Restart PowerShell after installing, then check:
```powershell
python --version
git --version
```

## 2. Fix DNS first (prevents the "getaddrinfo failed" error you hit before)

Settings > Network & internet > Wi-Fi (or Ethernet) > your connection > DNS server assignment > Edit > Manual > IPv4 on:
Preferred `1.1.1.1`, Alternate `1.0.0.1`. Then in an **Administrator** PowerShell: `ipconfig /flushdns`.

## 3. Unzip the project

Right-click the zip > Extract All, to `C:\Users\<you>\Desktop\civicsphere-backend`. Open that folder in VS Code (File > Open Folder), then open a terminal (Terminal > New Terminal). It should be PowerShell and show the project path.

## 4. PUSH TO GITHUB BEFORE YOU DO ANYTHING ELSE (protects you from another laptop failure)

1. On github.com click **+ > New repository**, name it `civicsphere-ng`, choose **Private**, do not add a README, click Create.
2. In the VS Code terminal:
```powershell
git init
git add .
git status
```
Check the list: it must **not** show `.env`. (`.gitignore` already excludes it.) Then:
```powershell
git commit -m "CivicSphere NG backend restored"
git branch -M main
git remote add origin https://github.com/Zeenah-Yusuf/CivicSphere-AI4Elections-Hackathon
git push -u origin main
```
GitHub will open a browser window to sign you in. Keep the repo **private** until after kickoff checks; the organisers' final submission needs a public fork of their template (see step 14).

## 5. Install the Python packages (10 to 20 minutes, PyTorch is large)

Easiest, one command:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup.ps1
```
Or manually:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```
Your prompt must start with `(.venv)`. If the download drops, run the same `pip install` line again; it resumes. If a pinned version fails on your Python, use `pip install -r requirements-loose.txt` instead.

## 6. Rebuild your `.env` (the secrets file)

In the project folder, copy `.env.example` to `.env` (setup.ps1 does this for you) and edit it in VS Code. You only need to fill two values.

**DATABASE_URL (from Neon)**
1. Go to neon.tech and sign in.
2. Open your project (named `civicsphere-db` if you used the earlier name).
3. Click **Connect** on the project dashboard.
4. Pick your branch (`main`), database and role, and tick or choose **Direct connection** (not pooled) if offered.
5. Copy the connection string. It looks like `postgresql://user:password@ep-xxxx.region.aws.neon.tech/dbname?sslmode=require`.
6. Paste it as the `DATABASE_URL=` line, exactly as copied. The code converts it for you.
7. If you forgot the password: Neon > your project > **Roles** > reset the password, then copy a fresh connection string.

**ADMIN_KEY (you make this one up, nothing to look up)**
```powershell
python -c "import secrets;print(secrets.token_urlsafe(24))"
```
Paste the output as `ADMIN_KEY=`. Use a **new** key for the server in step 12; keep both in your password manager.

**Leave the rest as it is** (`SIM_THRESHOLD=0.70`, `MIN_MARGIN=0.03`, `STT_ENABLED=false`, `CORS_ORIGINS=*`).

Never paste the DATABASE_URL into chats, screenshots or GitHub.

## 7. Check everything

```powershell
python -m scripts.check_env
```
You want `RESULT: READY`. The script tells you if a package is missing, the database is unreachable, tables are empty, or files are missing. Typical healthy result: `polling_units: 900`, `results: 900`, `claims: 300`, `reports: 400+`, `corpus_docs: 130+`.

## 8. Get the organiser's synthetic data (only if `check_env` says the files are missing)

```powershell
cd ..
git clone https://github.com/Rise-Networks-AI-Labs/-AI4Elections-Hackathon.git ai4elections-official
cd ai4elections-official
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python tools/generate_synthetic_data.py
Copy-Item data\synthetic\* ..\civicsphere-backend\data\synthetic\ -Force
cd ..\civicsphere-backend
.\.venv\Scripts\Activate.ps1
```
Also keep the briefs and templates: `Copy-Item ..\ai4elections-official\docs\* docs\ -Recurse -Force`.

## 9. If the database is EMPTY or you made a new Neon project

(Skip this if step 7 showed healthy counts.)
```powershell
python -m scripts.create_tables
python -m scripts.seed
python -m scripts.load_corpus
python -m scripts.embed_all
python -m scripts.train_triage
```
`embed_all` downloads the 2.3 GB model the first time (set `HF_HUB_DISABLE_SYMLINKS_WARNING=1` to silence a harmless warning).

## 10. Run it and prove it works

Terminal 1:
```powershell
uvicorn app.main:app --reload --reload-dir app
```
Wait for `Application startup complete.` Open http://127.0.0.1:8000/docs.
Terminal 2 (click the **+** in the VS Code terminal, then `.\.venv\Scripts\Activate.ps1`):
```powershell
python -m pytest
python -m scripts.smoke_ask
python -m scripts.demo_spine
python -m scripts.verify_chain verify
```
Expected: `13 passed`, `22/22 as expected`, the 9-step demo scene finishing with `valid: True`. Also run `python -m scripts.eval_voter dev` and `python -m scripts.eval_voter test`: you want 0 wrong answers on both (the thresholds in `.env.example` are 0.70 and 0.03).
Note: `.env` changes need a full restart of uvicorn (stop with Ctrl+C and start again).

## 11. Where you left off (status on 2 Dec 2026)

Done and tested:
- Voter Assistant in 5 languages (cited retrieval, abstention, decoys). Last results: dev 18/18, test 16/17, 0 wrong answers.
- Result Checker rules: precision 1.00, recall 1.00 on the 42 injected anomalies. Statistical layer found 0 extra, so it is a low-priority watchlist.
- Claim Desk (nearest reviewed claim, honest group-split result: 0.46 accuracy at full coverage, abstains on novel claims).
- Observe with idempotent offline sync, receipts, k-anonymity summary. Review queue. Evidence hash chain. Climate and access advisories.
- Review workbooks for Habibat and Precious (regenerate with `python -m scripts.export_review`).

Not done yet:
- **Lovable frontend (start today, use docs/LOVABLE_PROMPTS.md).**
- Oracle deployment with HTTPS (step 12). Frontend needs an HTTPS API.
- Voice: speech-to-text and text-to-speech were never tested (needs the VM resize and real recordings). Everything else works without voice.
- Habibat's and Precious's returned files, the third test set, and the required documents (Model Card, Safety and Limitations, Data Sheet, Evaluation Report).
- Fork of the official template repo for the final submission (step 14).

## 12. Oracle VM access and deployment

**The SSH key problem.** The key that lets you into the VM lived on the old laptop. Try in this order:
1. **Recover it.** Put the old laptop's drive in a USB enclosure or another PC and copy `C:\Users\zeena\.ssh\id_ed25519` and `id_ed25519.pub`. Put them in `C:\Users\<you>\.ssh\` on the new PC. Then `ssh -i %userprofile%\.ssh\id_ed25519 ubuntu@92.5.39.164` works as before.
2. **If you cannot recover it and nothing important is on the VM** (the app was not deployed there yet): terminate the instance in the Oracle console (Compute > Instances > your instance > More actions > Terminate) and create a new one: Ubuntu 24.04, shape VM.Standard.A1.Flex (try 4 OCPU and 24 GB), existing VCN `civicsphere-vcn` and its public subnet, public IPv4 on, and under SSH keys choose **Generate a key pair for me** and download BOTH files. Back them up in two places (password manager and a USB stick). If you see "out of capacity", retry later or pick another availability domain.
3. Update DuckDNS with the new public IP.

**Deploy (about 30 minutes).** From the project folder:
1. At duckdns.org create a subdomain (for example `civicsphere-ng`) pointing to the VM's public IP. Edit `deploy/Caddyfile` with your subdomain.
2. Oracle console > Networking > your VCN > public subnet > Security List: add ingress rules for TCP **80** and **443** from `0.0.0.0/0` (22 is already open).
3. Make `.env.server`: a copy of your `.env` with a **new** ADMIN_KEY.
4. Package and upload:
```powershell
tar -czf deploy.tgz --exclude=__pycache__ app scripts models static deploy requirements-server.txt
scp -i $env:USERPROFILE\.ssh\id_ed25519 deploy.tgz .env.server ubuntu@<VM_IP>:~/
```
5. On the VM (`ssh -i ... ubuntu@<VM_IP>`):
```bash
mkdir -p ~/apps/civicsphere && tar -xzf ~/deploy.tgz -C ~/apps/civicsphere
mv ~/.env.server ~/apps/civicsphere/.env && chmod 600 ~/apps/civicsphere/.env
sed -i 's/\r$//' ~/apps/civicsphere/deploy/setup_server.sh
bash ~/apps/civicsphere/deploy/setup_server.sh
sudo systemctl enable --now civicsphere
journalctl -u civicsphere -f
```
Wait for `Application startup complete.` (first start downloads the model), press Ctrl+C, then:
```bash
sudo systemctl restart caddy
curl -s http://127.0.0.1:8000/v1/health
```
6. From your PC: `curl https://<your-subdomain>.duckdns.org/v1/health`.
7. Add a cron job at cron-job.org hitting `https://<your-subdomain>.duckdns.org/v1/health/db` every 4 minutes (keeps Neon awake).

If the service keeps restarting, check memory with `free -h`; resize the VM to 4 OCPU / 24 GB (Instance > More actions > Edit shape).

## 13. The frontend with Lovable and Cloudflare Pages

1. Open `docs/LOVABLE_PROMPTS.md` and `docs/API_CONTRACT.md`. Paste the prompts into Lovable one at a time, in order. Check each screen before the next prompt (Lovable credits are limited).
2. In Lovable set the environment variable `VITE_API_BASE_URL` to `https://<your-subdomain>.duckdns.org` (use `http://127.0.0.1:8000` while testing locally).
3. Lovable > GitHub: connect and push the project to a new repo, for example `civicsphere-frontend`.
4. Cloudflare dashboard > Workers & Pages > Create > Pages > Connect to Git > pick that repo. Build command `npm run build`, output directory `dist`. Add `VITE_API_BASE_URL` in Cloudflare's environment variables too.
5. When you have your `*.pages.dev` address, put it in the VM's `.env` as `CORS_ORIGINS=https://<yourapp>.pages.dev`, then `sudo systemctl restart civicsphere`.
6. The reviewer screen asks for the admin key at runtime. **Never put the admin key in Lovable code or env vars.**

## 14. Final submission checklist (13 Dec)

- Fork the official template `Rise-Networks-AI-Labs/-AI4Elections-Hackathon` to your GitHub (public), put this backend in `backend/` and the Lovable code in `frontend/`, keep the MIT licence, and fill the official templates in `docs/05_templates` (Model Card, Safety and Limitations, Data Sheet, Evaluation Report, README).
- README must run from a fresh clone (list the commands from steps 5, 6, 9, 10) and disclose AI assistance (Claude helped write code and drafts; the team verified by tests and review).
- 3-minute demo video (max), prototype link, repository link.
- Confirm the final deadline time with the organisers.

## 15. Working with Habibat and Precious

```powershell
python -m scripts.export_review
```
Share `review\Habibat_review.xlsx`, `review\Precious_review.xlsx`, `review\templates\*` and `review\HOW_TO_USE.md`. When they return files:
```powershell
python -m scripts.import_review review\Habibat_returned.xlsx review\Precious_returned.xlsx
python -m scripts.embed_all
```
then restart uvicorn and rerun the evals. Score `data/tests/third_set.csv` once with `python -m scripts.eval_voter third`.

## 16. Suggested schedule (today is 2 Dec)

| Day | Do |
|---|---|
| Wed 2 Dec | Steps 1 to 10, push to GitHub, send review workbooks, Lovable prompts 1 to 2 |
| Thu 3 Dec | Deploy API (step 12), Lovable prompts 3 to 5 |
| Fri 4 to Sat 6 Dec | Lovable prompts 6 to 8, connect Cloudflare Pages, content freeze Sat 6 Dec |
| Sun 7 to Wed 10 Dec | Import reviews, score third set, documents, usability tests |
| Thu 11 Dec | Record the 3-minute demo, finalise documents |
| Fri 12 Dec | Fresh-clone test of the README, fork and push |
| Sat 13 Dec | Submit |

## 17. Troubleshooting

| Symptom | Fix |
|---|---|
| `getaddrinfo failed` or timeout connecting to Neon | Set DNS to 1.1.1.1 / 1.0.0.1 (step 2), try a VPN, retry |
| `ValidationError` ... `DATABASE_URL` | `.env` is missing or misspelled; copy `.env.example` |
| `No module named scripts.xxx` | Run from the project root and use `python -m scripts.name` (no `.py`) |
| `.venv\Scripts\Activate.ps1` blocked | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` |
| Server returns 404 at `/` | Use `/docs` or `/v1/health` |
| `.env` change ignored | Fully stop and restart uvicorn |
| `pytest` INTERNALERROR | Use `pytest<9`; `pytest.ini` already disables the asyncio plugin |
| Admin endpoint says 401 or 503 | Send header `X-API-Key: <ADMIN_KEY>`; 503 means ADMIN_KEY is empty |
| Model download stalls | Re-run the same command; it resumes |
| Very slow first request on the VM | Model loading; wait for `Application startup complete.` |
| Oracle "out of capacity" | Retry later, try another availability domain, or 1 OCPU first |

## 18. Folder map

```
app/            the API (core, models, ml, pipeline, services, api/v1/endpoints, schemas)
scripts/        data loading, evaluation, demo, review export/import, voice experiments
tests/          13 tests (10 unit, 3 integration)
deploy/         systemd service, Caddyfile, server setup script
docs/           API_CONTRACT.md, LOVABLE_PROMPTS.md (add the official briefs and templates here)
data/           synthetic/ (organiser data), tests/ (third test set), ui_messages.json (after review import)
models/         triage.joblib (created by train_triage)
static/audio/   pre-rendered answer audio (empty until TTS is run)
SETUP_NEW_PC.md this file          setup.ps1 one-step Windows setup
```

## 19. Command cheat sheet

```powershell
.\.venv\Scripts\Activate.ps1                      # every new terminal
uvicorn app.main:app --reload --reload-dir app     # run the API
python -m scripts.check_env                        # health check
python -m scripts.smoke_ask                        # voter smoke test (server running)
python -m scripts.eval_voter dev                   # or test, or third
python -m scripts.eval_results                     # result checker metrics
python -m scripts.eval_claims                      # claim desk honest metrics
python -m scripts.train_triage                     # retrain triage
python -m scripts.demo_spine                       # the cross-module demo scene
python -m scripts.verify_chain verify              # tamper check
python -m pytest                                   # tests
```
