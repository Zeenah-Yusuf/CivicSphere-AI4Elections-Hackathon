# CivicSphere NG

> A cited, multilingual, voice-first civic information and reporting tool for Nigerian voters, with one human review queue behind it.
> **Track:** 3, Inclusive and Multilingual Civic Tech (primary), with modules for Tracks 1, 2, 4 and 5 | **Team:** Nexus SafeSphere | **Status:** Prototype

**This prototype is not approved for operational electoral deployment.** It uses synthetic data from the organiser pack and touches no live electoral system.

## Problem

Many Nigerian voters cannot get a reliable answer to basic questions (where to vote, what to bring, what BVAS is) in their own language, by voice, on a cheap phone. Older people and people with disabilities face extra barriers. Rumours spread faster than corrections, and citizens who see a problem at a polling unit have no simple, safe way to report it and see that someone acted.

Full problem statement: [`docs/project/PROBLEM_STATEMENT.md`](docs/project/PROBLEM_STATEMENT.md). Track brief: [`docs/01_technical_briefs/track3_inclusive_multilingual_civic_tech.md`](docs/01_technical_briefs/track3_inclusive_multilingual_civic_tech.md), problem statements 3A, 3B and 3C.

## What it does (and does not do)

**Does**
- Answers voter questions in English, Pidgin, Hausa, Yoruba and Igbo, typed or spoken, using only approved answers with a source citation. If no approved answer fits, it says so and points to INEC.
- Guides older people and people with disabilities step by step ("Help me"), with large buttons, read-aloud and hold-to-talk.
- Lets anyone report a problem at a polling unit anonymously, offline first, with a receipt code to track it and see the reviewer's message.
- Sends rumours to a fact-checker queue with similar past claims, without ever giving a verdict itself.
- Flags result sheets with arithmetic or pattern problems for human review, with benign explanations shown for every flag.
- Keeps a tamper-evident log of every decision.

**Does NOT**
- Generate free text. Every answer is approved text with its source.
- Declare results, decide eligibility, judge whether a claim is true, or accuse anyone.
- Send reports to the police, security agencies or INEC.
- Collect names, phone numbers, voter ID numbers or any identity from reporters.
- Persuade, target or profile voters. It is nonpartisan.

## Demo

- Web app (main, Microsoft Azure): https://civicsphere-ng.southafricanorth.cloudapp.azure.com
- Web app (backups): https://civicsphere-ng.nexus-safesphere.workers.dev and https://civicsphere-ng.lovable.app
- API (live): https://civicsphere-ng.southafricanorth.cloudapp.azure.com/v1/health, interactive docs at https://civicsphere-ng.southafricanorth.cloudapp.azure.com/docs (backup on Oracle Cloud: https://civicsphere-ng.duckdns.org/docs)
- Demo video (3 minutes): [TO FILL: link]
- Screenshots: [`screenshots/`](screenshots/) (home, Hausa voice answer, answer with source, report receipt, reviewer queue)

## Repository layout

```
backend/     FastAPI API: voter assistant, voice, claims, results, reports, review queue, evidence log
frontend/    Progressive web app (React, Vite, Tailwind), generated with Lovable and edited by the team
docs/project/  Our submission documents (problem, methodology, architecture, model card, safety, datasheet, evaluation, API)
docs/01_technical_briefs/ ... docs/05_templates/   Organiser material, unchanged
data/synthetic/  Organiser synthetic data pack, unchanged
notebooks/, src/, tools/   Organiser starter material, unchanged
```

## Quick start

Tested on Windows 11 and Ubuntu 24.04 with Python 3.12. You need a Postgres database (we use Neon's free tier) and, for voice, a YarnGPT API key.

```bash
git clone https://github.com/Zeenah-Yusuf/CivicSphere-AI4Elections-Hackathon.git civicsphere && cd civicsphere/backend
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                 # fill DATABASE_URL, ADMIN_KEY, HASH_KEY; YARNGPT_API_KEY for voice
python -m scripts.check_env
python -m scripts.create_tables
python -m scripts.add_outcome_columns
python -m scripts.seed
python -m scripts.load_corpus
python -m scripts.embed_all
python -m scripts.train_triage
uvicorn app.main:app --reload --reload-dir app
python -m pytest
```

Expected result: `http://localhost:8000/v1/health` returns `{"status":"ok"}`, `python -m scripts.smoke_ask` prints cited answers, and 15 tests pass.

Frontend:

```bash
cd ../frontend
npm install
echo "VITE_API_BASE_URL=http://localhost:8000" > .env.local
npm run dev
```

## Data

Only synthetic and public data. No personal or live-system data.
- Organiser synthetic pack (`data/synthetic/`): polling units, results, held-out anomaly labels, incident reports, misinformation claims, accessibility survey, FAQ.
- Approved answer corpus written by the team from public INEC documents, each answer with a citation and date.
- Test question sets and translations written by the team's language reviewers.

Details: [`docs/project/DATASHEET.md`](docs/project/DATASHEET.md).

## How it works

Pure retrieval over an approved corpus with multilingual embeddings (BAAI/bge-m3), decoy entries and a margin rule so it abstains instead of guessing. Speech is transcribed by YarnGPT and goes through the same retrieval. Every module feeds one human review queue; every decision is written to a hash-chained evidence log. Architecture: [`docs/project/ARCHITECTURE.md`](docs/project/ARCHITECTURE.md). Method: [`docs/project/METHODOLOGY.md`](docs/project/METHODOLOGY.md).

## Results

| Module | Metric | Value | Test set | Notes |
|---|---|---|---|---|
| Voter Assistant | Correct answers / wrong answers | 18/18, 0 wrong (dev); 17/17, 0 wrong (test) | Team development sets (en, pcm) | Thresholds were tuned on these sets |
| Voter Assistant | Correct / wrong / correct refusals | 58/85 correct; 9 wrong; 18 false refusals | Independent third set from language reviewers (ha, yo, ig, en, pcm) | Scored once, no tuning afterwards |
| Voice (YarnGPT) | End-to-end correct answer | 37/40, 3 refusals, 0 wrong | 40 recorded clips, all 5 languages | Speech to answer through the live API |
| Voice (YarnGPT) | Transcription time per clip | 1.3 to 3.0 s | 17 recorded clips | Word error rate 18.4% on 40 clips (median 2.3 s) |
| Voice fallback (NaijaVox, our server) | Correct / safe refusals / wrong | 5 / 2 / 0 | 7 recorded clips, 5 languages | 11 to 16 s per clip |
| Claim Desk | Accuracy at full coverage | 0.46 | Unseen claim templates | Triage only; never a verdict |
| Result Checker | Rule precision / recall | 1.00 / 1.00 | 42 injected anomalies | Rules written knowing the anomaly types |
| Result Checker | Statistical watchlist precision / recall | 0.20 / 0.80 | 180 held-out results, 10 anomalies | Low-priority watchlist only |
| Report triage | Accuracy; recall for severity 3 to 4 | 0.56; 0.83 | Held-out incident reports | At the ceiling the data allows |

Full report, including failure cases: [`docs/project/EVALUATION_REPORT.md`](docs/project/EVALUATION_REPORT.md).

## Safety, privacy and limitations

Human oversight at every consequential step: fact-checkers decide rumours, reviewers decide report and result flags, and the voter assistant only returns approved text or abstains. Reports are anonymous, small counts are suppressed (k = 5), and reporters can delete their own report. Voice audio is sent to YarnGPT, a third-party service, and the app says so on screen. Reports and rumours can include up to 3 optional photos; location and camera details are removed and only reviewers can see them. If YarnGPT is unavailable, NaijaVox transcribes on our own server instead, and it can be set as the first choice so audio never leaves our server.

Read the full statement before using or extending this: [`docs/project/SAFETY_AND_LIMITATIONS.md`](docs/project/SAFETY_AND_LIMITATIONS.md). System card: [`docs/project/MODEL_CARD.md`](docs/project/MODEL_CARD.md).

## Accessibility and languages

- Languages: English, Nigerian Pidgin, Hausa, Yoruba, Igbo, for text and voice.
- Native-speaker review: Hausa and Yoruba by Habibat Oyiza Yusuf; Igbo by a native speaker who asked not to be named, coordinated by the lead engineer; Pidgin by the lead engineer.
- Accessibility: large touch targets, high contrast and large-text modes, Easy mode, read-aloud, haptic feedback, screen-reader labels. WCAG 2.2 AA audit: Lighthouse accessibility 100/100 on all nine pages (10 December 2026); see the evaluation report, section 7.
- Low bandwidth: installable offline-first web app; reports are queued on the phone and sent when a connection returns.

## Team and contributions

| Name | Role | GitHub |
|---|---|---|
| Zeenatudeen Yusuf | Lead engineer: backend, frontend, deployment | [@Zeenah-Yusuf](https://github.com/Zeenah-Yusuf) |
| Innocent Ojisua | Models: claim, result and accessibility modules, first model cards | [@innocentojisua](https://github.com/innocentojisua) |
| Habibat Oyiza Yusuf | Language lead: Hausa and Yoruba translations, test questions, voice recordings | [@Habibat-oyiza](https://github.com/Habibat-oyiza) |
| Precious Kulutuye | Sources, policy decisions, test questions, documents | [@honest01](https://github.com/honest01) |

## Licence and acknowledgements

- Code: MIT ([`LICENSE`](LICENSE)). Documents and team-created data: CC BY 4.0. Organiser material keeps the organisers' licence.
- Third parties: BAAI/bge-m3 embeddings (MIT), YarnGPT speech-to-text API (commercial service, terms at yarngpt.ai), FastAPI, SQLAlchemy, scikit-learn, sentence-transformers, React, Vite, Tailwind.
- **AI-tool assistance:** The team designed the system and wrote the core code. We used Claude (Anthropic) as a coding assistant for refactoring, some features and scripts, and document drafts, and Lovable to build the first version of the web app. Every change was reviewed, tested and approved by the team before it was committed. Non-English answers were machine-drafted, then corrected and signed off by native-speaker reviewers.
