# CivicSphere NG API contract (for the Lovable frontend)

Base URL: `VITE_API_BASE_URL` (for example `https://civicsphere-ng.duckdns.org`). All paths below start with `/v1`.
Interactive docs: `<base>/docs`. JSON schema: `<base>/openapi.json`.
Languages (`language` field): `en`, `pcm` (Pidgin), `ha` (Hausa), `yo` (Yoruba), `ig` (Igbo).
Admin endpoints need the header `X-API-Key: <ADMIN_KEY>`; the key is typed by the reviewer at runtime and kept only in memory.
All data is SYNTHETIC from the organiser pack. Unit ids look like `SIM-00001`. Show "Simulated data" on screens that list units.

## Health
- `GET /v1/health` returns `{"status":"ok"}`
- `GET /v1/health/db` returns `{"status":"ok","database":"reachable"}`

## Voter Assistant
`POST /v1/ask`
```json
{ "text": "Where can I vote?", "language": "en", "pu_id": "SIM-00001" }
```
`pu_id` is optional; when given, `advisories` for that unit are returned.
Response:
```json
{
  "status": "answered",                 // "answered" | "abstained" | "handoff"
  "text": "You vote in the polling unit where your name is enlisted...",
  "citation": "INEC, 2023 General Election Voting Procedures ...",
  "source_id": "CS-002",
  "source_date": "2026-11-27",
  "language": "en",
  "answer_language": "en",              // language of the returned text (falls back to en)
  "answer_review_status": "approved",   // "approved" | "draft_needs_review" (show a "draft translation" badge)
  "abstain_reason": null,               // when abstained: out_of_scope | low_similarity | ambiguous | injection | empty | ...
  "module": null,                       // when handoff: "claim" or "observe"
  "score": 1.0, "margin": 0.12,
  "advisories": [ { "kind": "climate|access|verification", "message": "...", "source": "..." } ],
  "audio_url": "/audio/CS-002_en.wav"   // null until audio is pre-rendered; play from <base> + audio_url
}
```
UI rules: always show `citation` under an answer; if `answer_review_status` is `draft_needs_review` show "Draft translation, not yet reviewed by a native speaker"; if `status` is `abstained` show `text` (it already points to INEC) and never retry silently; if `status` is `handoff` offer the Claim or Report screen.

## Voice (optional, behind a feature flag)
`POST /v1/voice/ask` multipart form: `audio` (file, webm/wav/mp3, under 2 MB), `language`, optional `pu_id`.
Returns the same fields as `/ask` plus `transcript` and `confirm_transcript` (true for ha/yo/ig: ask the user "Did we hear you correctly?" before acting). Returns 503 `stt_disabled` when voice is off: hide the microphone button in that case.

## Spine: places and units (simulated)
- `GET /v1/geo/states` returns `{"items":["Adamawa", ...], "note": "..."}`
- `GET /v1/geo/lgas?state=Lagos`
- `GET /v1/geo/wards?lga=Lagos LGA-1`
- `GET /v1/units?ward=Lagos L1-W1` returns `items` with `pu_id, state, lga, ward, settlement, registered_voters, accessible_venue, has_grid_power, network_coverage, distance_to_lga_hq_km, climate_risk`
- `GET /v1/units/{pu_id}/spine` returns `{ "unit": {...}, "advisories": [...], "open_items": [ { "id", "module", "priority", "summary" } ] }`

## Claim Desk (rumour check)
`POST /v1/claim`
```json
{ "text": "I heard voting is cancelled here", "language": "en", "pu_id": "SIM-00001",
  "channel": "whatsapp", "media_attached": false, "spread_estimate": 40 }
```
Returns `{ "status":"queued", "review_item_id": 12, "priority": 0.65, "suggested_label": "false|true|misleading|unverifiable|null", "similar_claims":[{"claim_id","label","similarity"}], "note":"..." }`.
This is triage, not a verdict: always show the note and "A fact-checker will review this." Never present `suggested_label` as the truth.

## Observe (offline-first reporting)
`POST /v1/report` (single) and `POST /v1/sync` (batch from the offline queue).
Operation:
```json
{ "operation_id": "<uuid generated on the device>", "pu_id": "SIM-00001", "category": "queue_management",
  "description": "Very long queue and no shade", "severity_hint": null,
  "has_photo_evidence": false, "client_timestamp": "2030-01-15T07:00:00Z" }
```
Categories used by the data: `queue_management, logistics_delay, intimidation, positive_practice, accessibility_barrier, equipment_failure, information_gap`.
`/v1/report` returns `{ "operation_id", "status":"accepted|duplicate|rejected", "receipt":"RCPT-...", "severity": 2 }`.
`POST /v1/sync` body `{ "client_id": "<random device id>", "operations": [ ...up to 100... ] }` returns
`{ "accepted":[ids], "duplicates":[ids], "rejected":[{"operation_id","reason"}], "receipts":{ "<operation_id>":"RCPT-..." } }`.
Resending the same `operation_id` is safe (returns `duplicate`). Remove an operation from the local queue when it appears in `accepted` or `duplicates`.
`GET /v1/receipt/{code}` returns `{ "receipt", "status":"received|under_review|handled", "category", "severity", "received_at" }`.
`GET /v1/observe/summary` returns counts per ward and category; cells below 5 are returned as `"<5"` (privacy threshold k=5).

## Result Checker
- `POST /v1/result/check` body `{registered_voters, accredited_voters, votes_a..votes_e, rejected_votes}` returns `{ "flags":[ {"rule","score","priority","explanation","benign_explanations":[...]} ], "note":"..." }`. Flags are prompts for human review, never accusations; always show `benign_explanations`.
- `GET /v1/result/flags?unit=&priority=high|low&limit=50` lists stored flags (`high` = rule based, `low` = statistical watchlist).
- `POST /v1/result/scan` (admin) rescans all synthetic results and fills the review queue.

## Review queue (reviewer dashboard)
- `GET /v1/queue?status=open&module=claim|result|observe&pu_id=&limit=50` returns `{ "open_by_module": {"claim":1,"result":42}, "items":[{"id","module","pu_id","priority","summary","status"}] }`
- `POST /v1/queue/{id}/resolve` (admin) body `{ "decision": "confirmed|dismissed|needs_followup", "note": "..." }`. Resolving an Observe item moves its receipt to `handled`; resolving a Claim item clears the unit's verification advisory.

## Shield (tamper-evident log)
`GET /v1/verify-chain` returns `{ "valid": true, "entries_checked": 378, "head_hash": "..." }` or `{ "valid": false, "first_broken_id": 2, "reason": "content_modified" }`.

## Errors
`422` validation (field problems), `429` rate limited (120 POST per minute per address), `401` bad admin key, `503` feature disabled, `500 internal_error`.
