# Architecture and Technical Design

## 1. Overview

CivicSphere NG is a progressive web app backed by one API. The polling unit is the shared key: answers, advisories, reports, rumours and result flags all attach to a unit, and all human decisions go through one review queue.

```mermaid
flowchart LR
  V[Voter / reporter<br>phone browser] --> UI[Web app<br>Azure VM, Node]
  R[Reviewer] --> UI
  UI -->|HTTPS| API[FastAPI on Azure VM<br>behind Caddy]
  API --> VA[Voter Assistant<br>bge-m3 retrieval]
  API --> STT[YarnGPT<br>speech-to-text]
  API --> CD[Claim Desk]
  API --> RC[Result Checker]
  API --> OB[Observe reports]
  VA --> DB[(Neon Postgres)]
  CD --> Q[Review queue]
  RC --> Q
  OB --> Q
  Q --> DB
  API --> LOG[Evidence log<br>hash chain]
  LOG --> DB
```

## 2. Components

| Component | Responsibility | Tech | Owner |
|---|---|---|---|
| Web app | Screens, offline report queue, voice recording, read-aloud | React, Vite, Tailwind, service worker, IndexedDB (Lovable) | Lead engineer |
| API | Routing, validation, rate limiting, admin key | FastAPI, Pydantic v2 | Lead engineer |
| Voter Assistant | Retrieval with abstention, guardrails | sentence-transformers, BAAI/bge-m3 | Lead engineer |
| Voice | Audio conversion, padding, transcription with fallback | ffmpeg, YarnGPT API, NaijaVox-2.0 via faster-whisper (CTranslate2 int8) | Lead engineer |
| Claim Desk, Result Checker, accessibility advisories | Triage and flags | scikit-learn, rules | Innocent Ojisua, lead engineer |
| Observe | Reports, receipts, triage, privacy summary | SQLAlchemy async, scikit-learn | Lead engineer |
| Review queue | One queue, decisions, reporter notes | FastAPI, Postgres | Lead engineer |
| Evidence log | Tamper-evident record | HMAC-SHA-256 chain, Postgres advisory lock | Lead engineer |
| Database | All records | Neon Postgres (managed, TLS) | Lead engineer |
| Hosting | Web app and API on one Microsoft Azure Ubuntu VM (South Africa North), HTTPS by Caddy, systemd services; backups: API on an Oracle Cloud VM, web app on Cloudflare Workers and Lovable | Microsoft Azure, Caddy, Oracle Cloud, DuckDNS, Cloudflare | Lead engineer |

<!-- update 9 Dec 2026: before 3. Data flow -->
### Added on 9 December 2026

- **Page suggestions.** A deterministic router (keyword rules in English, Pidgin, Hausa, Yoruba and Igbo; it also matches text without tone marks or hooked letters) sends incident-like messages to the Report screen and rumour-like messages to the Rumours screen. `/v1/ask`, `/v1/voice/ask` and `/v1/voice/transcribe` return `next_page` (`unit`, `report`, `rumours`, `track` or `ask`). The app shows a button and moves only when the person taps it. No AI model is involved.
- **Photo evidence.** Optional, up to 3 photos per report or rumour, 6 MB each. The server decodes each image and redraws it onto a blank image, which removes EXIF, GPS location, camera model and other metadata, then resizes it to at most 1600 px. Photos are stored in a private folder on the VM (not served publicly) and are shown only to reviewers who send the admin key. Deleting a report with its delete code deletes its photos.
- **Review queue.** Reading `GET /v1/queue` now needs the admin key, like the other review routes, because queue items contain report text.

## 3. Data flow

1. **Question:** text (or audio, transcribed first) goes to the guardrails, then retrieval. The answer is approved text with a citation, or a refusal. The question is stored only as a keyed hash in the evidence log.
2. **Voice:** audio is converted and padded on our server, sent to YarnGPT, and the transcript returned. If YarnGPT fails, NaijaVox transcribes it on our own server instead (about 11 to 16 s), so the audio does not leave our server. Setting `STT_ENGINE=naijavox` makes the on-server model the first choice. We do not store the audio. **YarnGPT's API documentation says uploaded audio can be kept for up to 12 months**, and the app tells users voice goes to a third party.
3. **Report:** saved on the phone first, then synced. The server stores the category, description, unit and time. No name, phone number or device identity is stored. The reporter gets a receipt and a delete code.
4. **Review:** reviewers see the queue, decide, and write a note. For reports, the note is shown on the reporter's receipt, so reviewers are told to write only what is safe to publish.
5. **Public summaries:** counts below 5 per ward and category are shown as "<5".
6. **Retention and deletion:** reporters can delete their own report with the delete code. Reports, photos and the evidence log of this deployment will be deleted 30 days after the Grand Finale (19 December 2026).

## 4. Models and logic

- **Retrieval:** bge-m3 embeddings for approved answers, paraphrase variants (`CS-###v#`) and out-of-scope decoys (`OOS-###`). Candidates are grouped by answer; a decoy at the top means refusal; otherwise the best answer needs similarity of at least 0.70 and a margin of at least 0.03 over the next real answer.
- **No large language model generates answers.** There are no prompts.
- **Guardrails:** input checks for prompt injection and empty input; output checks block partisan, persuasive or unsafe wording.
- **Fallbacks:** if a translation is missing, the English answer is shown with a note; if YarnGPT fails, NaijaVox transcribes on our server; if both fail, the user types; if the API is unreachable, reports stay queued on the phone.

## 5. Human oversight points

| Point | Who | What happens if no human is available |
|---|---|---|
| Rumours | Fact-checker | Stays "sent for review"; the app never shows a verdict |
| Reports | Reviewer | Status stays "received"; the reporter sees that |
| Result flags | Reviewer | Flags stay open; nothing is published |
| Answer content and translations | Precious (sources), native-speaker reviewers | Unreviewed text is labelled "Draft translation" |
| Voice transcript (ha, yo, ig) | The voter | The voter confirms or edits before any answer |

## 6. Security and privacy design

- **Authentication:** reviewer endpoints need an admin key in a header; the web app keeps it in memory only.
- **Secrets:** environment variables on the server, never in code or the web app. The YarnGPT key stays on the server.
- **Transport:** HTTPS everywhere (Caddy with automatic certificates; Neon over TLS).
- **Abuse:** 120 requests per minute per address; audio limited to 2 MB; text length limits.
- **Logging:** hash-chained evidence log; questions and reviewer notes stored there as keyed hashes, not plain text.
- **Dependencies:** pinned in `backend/requirements.txt`.

| Threat (STRIDE) | Component | Mitigation | Residual risk |
|---|---|---|---|
| Spoofing a reviewer | Review queue | Admin key header, HTTPS, key never stored in the browser | A single shared key; no per-reviewer accounts yet |
| Tampering with records | Evidence log | Hash chain with keyed hashes; verify endpoint names the first broken entry | Someone with database admin access could rewrite the whole chain; needs an external anchor |
| Repudiation of decisions | Review queue | Every decision logged with time and module | No per-person identity on decisions |
| Information disclosure | Reports | No identity collected; k = 5 suppression; delete codes | Free-text descriptions could contain personal details a reporter types |
| Information disclosure | Voice | Third-party notice on screen | YarnGPT may retain audio up to 12 months |
| Denial of service | API | Rate limit, size limits, single-worker queue for heavy work | One VM; no autoscaling |
| Elevation of privilege | API | Admin routes separated; validated inputs | Shared admin key |

## 7. Deployment and operations

- **Local:** see the README quick start.
- **Server:** Microsoft Azure Ubuntu 24.04 VM (Standard D2as_v7: 2 vCPU, 8 GB RAM, 4 GB swap) in South Africa North; `azure_setup.sh` in the repo root installs everything and sets up the two systemd services and Caddy (HTTPS). Backup: the Oracle Cloud Ubuntu VM (4 OCPU, 23 GB RAM); `backend/deploy/` holds its systemd unit, Caddyfile and setup script. A free uptime monitor calls `/v1/health/db` every 4 minutes.
- **Frontend:** Node server build (`NITRO_PRESET=node-server`) on the same Azure VM, behind Caddy; backup copies on Cloudflare Workers and Lovable.
- **Offline:** the app shell loads offline; reports queue on the phone and sync later. Questions and voice need a connection.
- **Resources:** the API uses about 0.5 GB RAM once the embedding model is loaded; voice needs no local model.

## 8. Scalability and sustainability

- **Cost drivers:** YarnGPT per-audio billing, database size, VM. The rest runs on free tiers.
- **Limits:** one VM and one worker; YarnGPT daily and concurrency caps apply to every plan.
- **Scaling path:** more API workers behind the same proxy; pre-rendered audio answers served from a CDN; local speech-to-text (NaijaVox, converted to a fast CPU format) as a fallback when the hosted service is down.
- **Handover:** open source (MIT), documented API, scripts to rebuild the database from the organiser pack.

## 9. Decisions log

| Date | Decision | Alternatives | Reason |
|---|---|---|---|
| Nov 2026 | Retrieval only, no generated answers | Retrieval-augmented generation | Zero unsupported answers by design |
| Nov 2026 | bge-m3 embeddings | TF-IDF; English-only re-ranker | Handles Pidgin and short questions; the English re-ranker wrongly rejected them |
| Nov 2026 | Decoys and a margin rule | Similarity threshold only | Fewer confident wrong answers on out-of-scope questions |
| Dec 2026 | Keyed hashes in the log and stateless delete codes | Plain SHA-256; stored codes | Short questions are guessable from plain hashes; no extra table |
| 8 Dec 2026 | YarnGPT for speech-to-text | NaijaVox local (12 to 15 s per clip); small Whisper (failed on Pidgin and Igbo) | 1.3 to 3 s per clip and all five languages |
| 8 Dec 2026 | NaijaVox on our server as automatic fallback | Text only when YarnGPT fails | Keeps voice working during outages, credit limits or daily caps, and gives a private option; always asks the user to confirm its transcript |
| 8 Dec 2026 | Pad audio to 2.5 s on the server | Ask users to speak longer | YarnGPT rejects clips under 2 s; short questions are common |
| 8 Dec 2026 | Reviewer note shown on the reporter's receipt | Fixed status text only | Reporters see what was done; reviewers warned to write publicly safe notes |
| Nov 2026 | No automatic routing of reports to police | Auto-alerts | Rule 4 (humans decide), anonymity, unverified reports |
