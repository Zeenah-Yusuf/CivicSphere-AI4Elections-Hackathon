# CivicSphere NG API contract (updated 9 December 2026)

This replaces the earlier contract. Changes since the last version:
- Photo evidence for reports and rumours (see "Photo evidence"). Location and camera details are removed on the server; only reviewers can see photos.
- `GET /v1/queue` now needs the reviewer key, like the other review endpoints. Queue items carry `photo_count`.
- New `next_page` field on `/v1/ask`, `/v1/voice/ask` and `/v1/voice/transcribe`: the screen to offer next (see "Next page" below).
- The router now spots reports and rumours in all five languages, so "there is a long queue at my polling unit" goes to the Report screen instead of a voting answer.
- New answers: CS-101 (help for voters with a disability), CS-107 (collecting a PVC), CS-108 (contacting INEC), CS-109 (2027 election dates).
- Voice is live. Speech is transcribed by YarnGPT, a third-party service. Keep the Hold to talk button visible.
- New `POST /v1/voice/transcribe` route (transcript only, for the Help me flow).
- Review queue items for reports now carry `receipt`, `category` and `report_status`.
- Queue decisions now control report status: `needs_followup` = under review, `confirmed` = handled.

Base URL: `VITE_API_BASE_URL` (`https://civicsphere-ng.southafricanorth.cloudapp.azure.com` on the main Azure deployment; `https://civicsphere-ng.duckdns.org` on the Oracle backup). All paths start with `/v1`.
Interactive docs: `<base>/docs`. JSON schema: `<base>/openapi.json`.

Languages (`language` field): `en` English, `pcm` Pidgin, `ha` Hausa, `yo` Yoruba, `ig` Igbo.

Admin endpoints need the header `X-API-Key: <reviewer key>`. The reviewer types the key at runtime. Keep it in memory only: never in code, environment variables, localStorage or cookies.

All unit, result and report data is SYNTHETIC from the organiser pack. Unit ids look like `SIM-00001`. Show "Simulated data" on every screen that lists units or results.

---

## Health
- `GET /v1/health` returns `{"status":"ok"}`
- `GET /v1/health/db` returns `{"status":"ok","database":"reachable"}`

---

## Voter Assistant

`POST /v1/ask`
```json
{ "text": "Where can I vote?", "language": "en", "pu_id": "SIM-00001" }
```
`pu_id` is optional. When given, `advisories` for that unit are returned.

Response:
```json
{
  "status": "answered",
  "text": "You vote in the polling unit where your name is enlisted...",
  "citation": "INEC, 2023 General Election Voting Procedures ...",
  "source_id": "CS-002",
  "source_date": "2026-11-27",
  "language": "en",
  "answer_language": "en",
  "answer_review_status": "approved",
  "abstain_reason": null,
  "module": null,
  "score": 1.0,
  "margin": 0.12,
  "advisories": [ { "kind": "climate", "message": "...", "source": "..." } ],
  "audio_url": "/audio/CS-002_en.wav",
  "next_page": { "page": "unit", "category": null }
}
```

Field values:
- `status`: `answered` | `abstained` | `handoff`
- `answer_language`: language of the returned text. It can fall back to `en` if no translation exists.
- `answer_review_status`: `approved` | `draft_needs_review`
- `abstain_reason` (when abstained): `out_of_scope` | `low_similarity` | `ambiguous` | `injection` | `empty` | other
- `module` (when handoff): `claim` | `observe`
- `advisories[].kind`: `climate` | `access` | `verification`
- `audio_url`: may be `null`. When present, play `<base> + audio_url`.

UI rules:
- Always show `citation` and `source_date` under an answer.
- If `answer_review_status` is `draft_needs_review`, show "Draft translation, not yet reviewed by a native speaker".
- If `answer_language` differs from the chosen language, show "Shown in English: no translation yet".
- If `status` is `abstained`, show `text` (it already points to INEC). Never retry silently.
- If `status` is `handoff`, offer the Rumours screen (`claim`) or the Report screen (`observe`).
- If `next_page` is not null, show a button under the answer (see "Next page").
- Show advisories above the answer, colour-coded (climate blue, access amber, verification red), always with an icon and text.

---

## Voice

Speech is transcribed by YarnGPT, a third-party service. Show under every Hold to talk button: "Voice is transcribed by YarnGPT, a third-party service. Hold the button and speak for at least 2 seconds."

Audio formats: webm (browser MediaRecorder), wav, mp3, m4a, ogg. Maximum 2 MB. Short audio is padded on the server.

### `POST /v1/voice/ask`
Multipart form: `audio` (file), `language`, optional `pu_id`.

Returns every field of `/v1/ask`, plus:
- `transcript`: what was heard.
- `stt_engine`: `yarngpt` or `naijavox` (transcribed on our own server; slower). When it is `naijavox`, show "Transcribed on our own server".
- `confirm_transcript`: `true` for `ha`, `yo` and `ig`, and for every language when `stt_engine` is `naijavox`. When true, show the transcript and ask "Did we hear you correctly?" with Yes and Edit buttons before showing the answer. Edit puts the transcript in the text box so the user can correct and send it through `/v1/ask`.

### `POST /v1/voice/transcribe`
Multipart form: `audio` (file), `language`.

Returns only the transcript, with no answer:
```json
{ "transcript": "ibo ni mo ti lè dìbò?", "language": "yo", "next_page": { "page": "unit", "category": null } }
```
Used by the Help me flow to match spoken choices (a state, an LGA or an action). Always ask the user to confirm a match before acting on it.

### Next page
`next_page` is `null` or `{ "page": ..., "category": ... }`.

| `page` | Screen | When |
|---|---|---|
| `unit` | My place to vote | Questions about where to vote or finding a polling unit |
| `report` | Report | Something happening at a voting place: long queue, violence, vote buying, BVAS not working, no ramp, late start |
| `rumours` | Rumours | Something the person heard: "I heard...", "is it true...", WhatsApp messages |
| `track` | Track my report | A receipt code or "my report" |
| `ask` | Ask | "Ask a question" said in the Help me flow |

`category` is set only for `report`: `queue_management`, `intimidation`, `accessibility_barrier`, `equipment_failure` or `logistics_delay`. Preselect it on the Report form; the person can change it.

Rules:
- Show the suggestion as a large button. Move only when the person taps it. Never change screens on your own.
- For `rumours`, put the person's own words (the question text or transcript) in the claim box.
- For `report`, do not copy the transcript into the description (it may hold personal details).
- The suggestion is made by fixed keyword rules in the five languages, with no AI model.

### Voice errors (both routes)
- `422` (`undecodable_audio` or `no_speech_detected`): show "We could not hear that clearly. Try again or type your question."
- `413` `audio_too_large`: show "That recording is too long. Please keep it short."
- `503` `stt_disabled`: show "Voice is not available right now. Type your question below." Keep the button visible.

---

## Places and units (simulated)
- `GET /v1/geo/states` returns `{"items":["Adamawa", ...], "note": "..."}`
- `GET /v1/geo/lgas?state=Lagos` returns `{"items":[...]}`
- `GET /v1/geo/wards?lga=Lagos LGA-1` returns `{"items":[...]}`
- `GET /v1/units?ward=Lagos L1-W1` returns `items`, each with `pu_id, state, lga, ward, settlement, registered_voters, accessible_venue, has_grid_power, network_coverage, distance_to_lga_hq_km, climate_risk`
- `GET /v1/units/{pu_id}/spine` returns `{ "unit": {...}, "advisories": [...], "open_items": [ { "id", "module", "priority", "summary" } ] }`

Link "Find my real polling unit" to https://cvr.inecnigeria.org/pu

---

## Rumours (Claim Desk)

`POST /v1/claim`
```json
{ "text": "I heard voting is cancelled here", "language": "en", "pu_id": "SIM-00001",
  "channel": "whatsapp", "media_attached": false, "spread_estimate": 40 }
```
`channel`: `whatsapp` | `facebook` | `x_post` | `sms` | `other`. `spread_estimate`: 0 to 100. `pu_id` is optional.

Returns:
```json
{ "status": "queued", "review_item_id": 12, "upload_token": "3FA9C1D2E7", "priority": 0.65,
  "suggested_label": "false",
  "similar_claims": [ { "claim_id": "...", "label": "false", "similarity": 0.84 } ],
  "note": "..." }
```
`suggested_label`: `false` | `true` | `misleading` | `unverifiable` | `null`.

This is triage, not a verdict. Always show `note` and "A fact-checker will review this." Never present `suggested_label` as the truth. Show it only as small text: "Looks similar to claims reviewed as: false".

---

## Reports (offline first)

### Operation
```json
{ "operation_id": "<uuid generated on the device>", "pu_id": "SIM-00001",
  "category": "queue_management", "description": "Very long queue and no shade",
  "severity_hint": null, "has_photo_evidence": false,
  "client_timestamp": "2027-01-16T07:00:00Z" }
```
Categories: `queue_management`, `logistics_delay`, `intimidation`, `positive_practice`, `accessibility_barrier`, `equipment_failure`, `information_gap`. Show friendly translated names.

### `POST /v1/report` (single)
Returns `{ "operation_id", "status": "accepted|duplicate|rejected", "receipt": "RCPT-...", "severity": 2, "delete_code": "AB12CD34EF" }`.

Show the receipt AND the delete code: "Keep these. The delete code is the only way to remove your report."

### `POST /v1/sync` (batch from the offline queue)
Body: `{ "client_id": "<random device id>", "operations": [ ...up to 100... ] }`

Returns:
```json
{ "accepted": ["<operation_id>"], "duplicates": ["<operation_id>"],
  "rejected": [ { "operation_id": "...", "reason": "..." } ],
  "receipts": { "<operation_id>": "RCPT-..." },
  "delete_codes": { "<operation_id>": "<code>" } }
```
Resending the same `operation_id` is safe (returns `duplicate`). Remove an operation from the local queue when it appears in `accepted` or `duplicates`.

### `GET /v1/receipt/{code}`
Returns:
```json
{ "receipt": "RCPT-A45229EE50", "status": "under_review", "category": "information_gap", "severity": 3,
  "outcome_note": "We have shared this with the voter information desk for checking.",
  "updated_at": "2026-12-08T19:46:58.202294", "received_at": "2026-12-07T00:03:37.952000" }
```
`outcome_note` is the reviewer's message to the reporter, or `null`. `updated_at` is when a reviewer last changed the status, or `null`. Returns `404` if the receipt is unknown.

If `outcome_note` is not null, show it in a card titled "Message from the reviewer", with a "Read aloud" button.

Status meanings for the reporter:
- `received`: "We have your report."
- `under_review`: "A reviewer is looking at your report."
- `handled`: "A reviewer has looked at your report and marked it handled."

### `POST /v1/report/delete`
Body: `{ "receipt": "RCPT-...", "delete_code": "AB12CD34EF" }`. Deletes the report and its review item. Returns `{"status":"deleted"}`, or `404` `not_found_or_invalid_code` (the same answer for both cases).

### `GET /v1/observe/summary`
Counts per ward and category. Cells below 5 are returned as `"<5"` (privacy threshold).

Rules for the Report screen:
- Reports are anonymous. Never ask for a name, phone number or email.
- State: "Reports are anonymous and are not sent to INEC."
- State: "CivicSphere NG does not send reports to the police or security agencies. If you are in danger, contact your local police station. You can take your receipt code to any official channel."
- Link to INEC's contact page: https://inecnigeria.org/contact-us/
- Do not show any phone numbers.

---

## Result Checker
- `POST /v1/result/check` body `{ "registered_voters", "accredited_voters", "votes_a", "votes_b", "votes_c", "votes_d", "votes_e", "rejected_votes" }` returns `{ "flags": [ { "rule", "score", "priority", "explanation", "benign_explanations": [...] } ], "note": "..." }`
- `GET /v1/result/flags?unit=&priority=high|low&limit=50` lists stored flags. `high` = rule based, `low` = statistical watchlist.
- `POST /v1/result/scan` (admin) rescans all synthetic results and fills the review queue.

Flags are prompts for human review, never accusations. Always show `benign_explanations` and the text "Flags are prompts for review, not accusations."

---

## Photo evidence

Optional, up to 3 photos per report or rumour, 6 MB each (JPEG, PNG or WebP). Resize in the browser to at most 1600 px before sending.

The server redraws every photo onto a blank image, which removes EXIF, GPS location, camera model and other metadata, and stores it in a private folder that is not public. Deleting a report with its delete code also deletes its photos.

### `POST /v1/report/photo`
Multipart form: `receipt`, `delete_code`, `photo`. Send after `/v1/report` or `/v1/sync` returns the receipt and delete code.

### `POST /v1/claim/photo`
Multipart form: `review_item_id`, `upload_token`, `photo`. Both values come from the `/v1/claim` response. Keep `upload_token` in memory only.

Success (both):
```json
{ "status": "stored", "photo_id": "1e40...", "photos": 1, "max_photos": 3,
  "note": "Location and camera details were removed from the photo. Only reviewers can see it." }
```
Errors: `404` `not_found_or_invalid_code`, `409` `photo_limit_reached`, `413` `photo_too_large`, `422` `not_an_image` or `unsupported_image_type`.

### Reviewer only (header `X-API-Key`)
- `GET /v1/queue/{item_id}/photos` returns `{"items": [{"photo_id", "width", "height", "created_at"}]}`
- `GET /v1/evidence/{photo_id}` returns the JPEG. Fetch it with the header and show it through `URL.createObjectURL`; never put the key in a URL.

Rules:
- Above the photo button show: "Do not photograph faces, ballot papers or anyone's voter card." (Photographing a ballot paper is not allowed.)
- During the hackathon and usability tests, use test photos only (no real people).

---

## Review queue (Reviewer screen, admin)

### `GET /v1/queue` (admin)
Query: `status=open|resolved`, `module=claim|result|observe`, `pu_id=`, `limit=50` (max 200).

Returns:
```json
{
  "open_by_module": { "claim": 2, "observe": 3 },
  "items": [
    { "id": 5, "module": "observe", "pu_id": "SIM-00338", "priority": 1.0,
      "summary": "intimidation (severity 4): ...", "status": "open",
      "receipt": "RCPT-FA9214E88C", "category": "intimidation", "report_status": "received",
      "photo_count": 1 }
  ]
}
```
`receipt`, `category` and `report_status` appear only on `observe` items. `photo_count` is on every item.

### `POST /v1/queue/{id}/resolve` (admin)
Body: `{ "decision": "needs_followup|confirmed|dismissed", "note": "..." }`

| decision | Queue item | Report receipt (observe) | Other effects |
|---|---|---|---|
| `needs_followup` | stays open | `under_review` | none |
| `confirmed` | resolved | `handled` | claim: clears the unit's verification advisory; result: marks flags reviewed |
| `dismissed` | resolved | `handled` | same as confirmed |

Use `needs_followup` for "Mark under review" and `confirmed` for "Mark handled". Any other decision returns `422`. Resolving an item that is already resolved returns `409` `already_resolved`. Unknown id returns `404`.

For `observe` items, the note is shown to the reporter on their receipt as `outcome_note`, and `updated_at` is set. Tell reviewers above the note field: "The note is shown to the reporter on their receipt. Write only what is safe for the public to read. Do not include names or personal details."

---

## Shield (tamper-evident log)
`GET /v1/verify-chain` returns `{ "valid": true, "entries_checked": 378, "head_hash": "..." }`, or `{ "valid": false, "first_broken_id": 2, "reason": "content_modified" }`.

Show a green "Record intact, N entries checked" or a red "Tampering detected at entry X", with a Refresh button.

---

## Errors
- `401`: wrong reviewer key. Show "Reviewer key not accepted."
- `404`: not found.
- `409`: already done (for example, already resolved).
- `413`: file too large.
- `422`: validation problem, or audio not understood.
- `429`: rate limited (120 requests per minute per address). Show "Too many requests. Please wait a moment."
- `503`: feature unavailable.
- `500` `internal_error`: show "Something went wrong. Please try again."

Network failure: show a friendly banner and keep any unsent reports in the offline queue.

---

## Privacy notes

- Logged: a keyed hash of each question, the module, the decision and the time, in the hash-chained evidence log. No IP addresses or device identifiers are stored in the database.
- Reports: category, description, unit and time. No identity. The reporter deletes a report with `POST /v1/report/delete`.
- Photos (optional): redrawn on our server so location, camera and other metadata are removed; resized to 1600 px; kept in a private folder on the VM; visible only to reviewers with the admin key; deleted with the report.
- Voice: audio is converted on our server and sent to YarnGPT for transcription, or transcribed on our own server by NaijaVox if YarnGPT is unavailable. We do not store audio. YarnGPT may retain uploaded audio (see SAFETY_AND_LIMITATIONS.md).
- Retention: Reports, photos and the evidence log of this deployment will be deleted 30 days after the Grand Finale (19 December 2026).

## Changelog

| Version | Date | Change |
|---|---|---|
| 1.0 | 27 Nov 2026 | Voter Assistant, Claim Desk, Result Checker, Observe, queue, Shield |
| 1.1 | 5 Dec 2026 | Keyed hashes, delete codes, k-anonymity summary |
| 1.2 | 8 Dec 2026 | Voice via YarnGPT, `/v1/voice/transcribe`, receipt `outcome_note` and `updated_at`, queue report fields |
| 1.3 | 8 Dec 2026 | NaijaVox fallback on our server; `stt_engine` in voice responses; voice requests can take up to 20 s |
| 1.4 | 9 Dec 2026 | `next_page` suggestions in five languages; photo evidence for reports and rumours; `GET /v1/queue` needs the admin key; answers CS-101, CS-107, CS-108, CS-109 |
