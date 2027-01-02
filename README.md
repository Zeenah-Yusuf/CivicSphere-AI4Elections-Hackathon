# CivicSphere NG

A cited, multilingual voter information and civic reporting app for Nigeria, in English, Nigerian Pidgin, Hausa, Yoruba and Igbo, by voice or text. Behind it is one shared, polling-unit-centred trust layer: a Voter Assistant, a Claim Desk, a Result Checker, offline-first reporting with photo evidence, one human review queue and a tamper-evident evidence log.

Built for the **#AI4Elections Hackathon 2026, Track 3 (Inclusive and Multilingual Civic Tech)** by team **Nexus SafeSphere**.
**Prototype on synthetic data. Not an official INEC service and not approved for operational electoral deployment.**

## Live

| What | Address |
|---|---|
| Web app (Microsoft Azure, main) | https://civicsphere-ng.southafricanorth.cloudapp.azure.com |
| Web app (Cloudflare, backup) | https://civicsphere-ng.nexus-safesphere.workers.dev |
| Web app (Lovable, original build) | https://civicsphere-ng.lovable.app |
| API and its documentation | https://civicsphere-ng.southafricanorth.cloudapp.azure.com/docs |
| API (Oracle Cloud, backup) | https://civicsphere-ng.duckdns.org/docs |

## Principles (from the hackathon rules)

- **Nonpartisan.** Partisan questions ("who should I vote for?") are refused in all five languages before any matching.
- **Humans decide.** Every module only informs, flags or assists; reviewers decide in one queue.
- **No generated answers.** The Voter Assistant is pure retrieval: it returns approved text with its source, or says it cannot answer.
- **Synthetic data only** (the organiser pack, plus a fixed-seed synthetic climate layer). The answers are drafted from public INEC documents, with citations.
- No live or third-party electoral systems are touched.

## Repository layout

```
app/          FastAPI backend (API, answer pipeline, guardrails, services)
frontend/     Web app (React, TanStack Start, installable PWA)
scripts/      Setup, evaluation and training scripts; scripts/maintenance/ holds one-off patch scripts
tests/        Backend unit and integration tests
data/         Organiser synthetic data and interface text
deploy/       Server setup, systemd service and Caddy configuration
docs/project/ Submission documents (see below)
docs/models/  Model cards per module
notebooks/    Organiser starter notebooks
```

## Quick start

Backend (Python 3.12). Full steps: [docs/project/PROJECT_README.md](docs/project/PROJECT_README.md).

```
git clone https://github.com/Zeenah-Yusuf/CivicSphere-AI4Elections-Hackathon.git
cd CivicSphere-AI4Elections-Hackathon
python -m venv .venv && .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env     # fill DATABASE_URL and ADMIN_KEY
python -m scripts.check_env
python -m scripts.create_tables && python -m scripts.seed && python -m scripts.load_corpus && python -m scripts.embed_all && python -m scripts.train_triage
uvicorn app.main:app --reload --reload-dir app
python -m pytest
```

API documentation at `/docs`; the contract for the frontend is in [docs/API_CONTRACT.md](docs/API_CONTRACT.md).

Frontend (Node.js 20 or later). Details: [frontend/README.md](frontend/README.md).

```
cd frontend
copy .env.example .env     # VITE_API_BASE_URL = the backend address
npm install
npm run dev
npm test
```

## Modules

| Module | Track | What it does | Evaluation result |
|---|---|---|---|
| Voter Assistant | 3 | Cited retrieval in en, pcm, ha, yo, ig with decoys and abstention; answers in the language asked | Dev 29/29 and test 29/29 with 0 wrong. Independent third set: **58/85 (68%)**, 9 wrong, most misses were refusals; 62/85 after targeted fixes (set no longer held out) |
| Look up the law | 3 | Search the Electoral Act 2026 and read the matching sections word for word, with section number and PDF page; nothing AI-written; nothing shown below a score cut-off | Cut-off set with `scripts/check_law.py` on sample questions |
| Voice | 3 | Speech to text (YarnGPT, with NaijaVox on our server as fallback) | 40 clips in 5 languages: **37/40 right answers, 3 refusals, 0 wrong**; median 2.3 s |
| Claim Desk | 1 | Nearest reviewed claim, risk priority, abstains on new claims | 0.46 accuracy at full coverage on unseen templates; triage only |
| Result Checker | 2 | Rule engine (5 anomaly types) plus statistical watchlist | Rules: precision 1.00, recall 1.00 on 42 injected anomalies |
| Observe | 5 | Offline reports with photos (location data removed), receipts, triage; a Call 112 line; clusters of reports from one polling unit raised for reviewers | Triage accuracy 0.56; recall 0.83 for severity 3 and 4 |
| Shield | 4 | SHA-256 hash chain, tamper detection, threat model | Edited entry detected at its position |
| Climate access | cross | Synthetic risk and access advisories per unit | Not a forecast |

Accessibility: Lighthouse accessibility 100/100 on all nine pages, plus manual keyboard, zoom, letter and TalkBack checks. Full results: [docs/project/EVALUATION_REPORT.md](docs/project/EVALUATION_REPORT.md).

## Limits (stated up front)

- Synthetic data: results will differ on real data. The result rules were written knowing the injected anomaly types.
- The dev and test sets were written with the development team's AI assistant and used for tuning; the honest measure is the independent third set, written by the language reviewers and scored once.
- Hausa, Yoruba and Igbo do worse than English on the third set, mostly through refusals. This is the main gap to close.
- Voice sends audio to YarnGPT; the app says so before recording and offers typing instead.
- The statistical anomaly layer found no anomalies the rules missed; it is a low-priority watchlist.

Full list: [docs/project/SAFETY_AND_LIMITATIONS.md](docs/project/SAFETY_AND_LIMITATIONS.md).

## Submission documents

Problem statement, methodology, architecture, model card, safety and limitations, datasheet, evaluation report and API reference: [docs/project/](docs/project/).

## Team: Nexus SafeSphere

| Name | Role | GitHub |
|---|---|---|
| Zeenatudeen Yusuf | Lead engineer: backend, frontend, deployment | [@Zeenah-Yusuf](https://github.com/Zeenah-Yusuf) |
| Innocent Ojisua | Models: claim, result and accessibility modules | [@innocentojisua](https://github.com/innocentojisua) |
| Habibat Oyiza Yusuf | Language lead: Hausa and Yoruba | [@Habibat-oyiza](https://github.com/Habibat-oyiza) |
| Precious Kulutuye | Sources, policy and legal review | [@honest01](https://github.com/honest01) |

With thanks to our Igbo language reviewer.

## AI assistance disclosure

The team designed the system and wrote the core code. We used Claude (Anthropic) as a coding assistant for refactoring, some features and scripts, and document drafts, and Lovable to build the first version of the web app. Every change was reviewed, tested and approved by the team before it was committed. Non-English answers were machine-drafted, then corrected and signed off by native-speaker reviewers.

## On-server voice fallback

The NaijaVox model is not stored in the repo. To rebuild it: `pip install faster-whisper transformers torch`, then `ct2-transformers-converter --model Axiveri/NaijaVox-2.0 --output_dir models/naijavox-ct2 --quantization int8`. Without it, voice still works through YarnGPT and falls back to typing.

## Licence

MIT for code. Documents and data follow the hackathon template licences.
