# CivicSphere NG (backend)

One shared, polling-unit-centred trust layer for elections: a cited, multilingual Voter Assistant, a Claim Desk, a Result Checker,
offline-first Observe reporting, one human review queue and a tamper-evident evidence log.
Built for the #AI4Elections Hackathon 2026 by team Nexus SafeSphere. **Not approved for operational electoral deployment.**

## Principles (from the hackathon rules)
- Nonpartisan. Humans decide: every module only flags, assists or informs.
- Synthetic data only (the organiser pack, with a fixed-seed synthetic climate layer). The FAQ corpus is drafted from public INEC documents with citations.
- No live or third-party electoral systems are touched.
- The Voter Assistant is pure retrieval: it never generates text, it returns approved text with its source, or abstains.

## Quick start
See `docs/project/PROJECT_README.md` for full setup steps.
```
python -m venv .venv && .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env     # fill DATABASE_URL and ADMIN_KEY
python -m scripts.check_env
python -m scripts.create_tables && python -m scripts.seed && python -m scripts.load_corpus && python -m scripts.embed_all && python -m scripts.train_triage
uvicorn app.main:app --reload --reload-dir app
python -m pytest
```
API docs at `/docs`; contract for the frontend in `docs/API_CONTRACT.md`.

## Modules
| Module | Track | What it does | Honest evaluation result |
|---|---|---|---|
| Voter Assistant | 3 | Cited retrieval in en/pcm/ha/yo/ig with decoys and abstention | Measured at thresholds 0.75/0.03: dev 18/18, test 16/17, 0 wrong answers. A sweep on both sets says 0.70/0.03 gives 0 wrong and 0 false refusals (re-run `eval_voter dev` and `test` to confirm). Development sets, see limits |
| Claim Desk | 1 | Nearest reviewed claim, risk priority, abstains on novel claims | 0.46 accuracy at full coverage on unseen templates; use as triage only |
| Result Checker | 2 | Rule engine (5 anomaly types) plus statistical watchlist | Rules: precision 1.00, recall 1.00 on 42 injected anomalies; statistical layer adds none |
| Observe | 5 | Idempotent offline sync, receipts, triage, k-anonymity summary | Triage at its data ceiling (0.56 accuracy, recall 0.83 for severity 3 and 4) |
| Shield | 4 | SHA-256 hash chain, tamper detection, threat model | Edited entry detected at its position |
| Climate access | cross | Synthetic risk and access advisories per unit | Not a forecast |

## Limits (stated up front)
- Synthetic data: results will differ on real data. Rules were written knowing the injected anomaly types.
- Evaluation sets for the Voter Assistant were written by the development team's AI assistant and tuned against; the final honest test is the independent third set.
- Non-English answers are drafts until a native speaker signs off and are labelled as such.
- Voice (speech-to-text, text-to-speech) is experimental and disabled by default.
- The statistical anomaly layer found no anomalies the rules missed; it is a low-priority watchlist.

## AI assistance disclosure
Code, drafts and evaluation scripts were written with the help of Claude (Anthropic). The team verified them by running the unit and integration tests, evaluating on held-out labels, and reviewing outputs. Non-English corpus text was machine-drafted and is pending native-speaker review.

## Licence
MIT for code. Documents and data follow the hackathon template licences.

## Submission documents
Problem statement, methodology, architecture, system card, safety and limitations, datasheet, evaluation report and API reference: see [docs/project/](docs/project/).

## On-server voice fallback
The NaijaVox model is not stored in the repo. To rebuild it: `pip install faster-whisper transformers torch` then `ct2-transformers-converter --model Axiveri/NaijaVox-2.0 --output_dir models/naijavox-ct2 --quantization int8`. Without it, voice still works through YarnGPT and falls back to typing.
