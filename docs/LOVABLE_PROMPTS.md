# Lovable prompts for the CivicSphere NG frontend

How to use: paste ONE prompt at a time into Lovable, in order. Wait for the result, click through it, fix problems with a short follow-up, then move on (credits are limited).
Before prompt 1 set the Lovable environment variable `VITE_API_BASE_URL` (the API address; see docs/API_CONTRACT.md). Attach docs/API_CONTRACT.md to the first prompt if Lovable allows file attachments, otherwise paste its endpoint list.
Rules that apply to every prompt: never put the admin key in code or environment variables; label all unit data "Simulated data"; the app must work in English, Pidgin, Hausa, Yoruba and Igbo.

---
## Prompt 1: foundation (do this first)
Build a React + Vite + Tailwind progressive web app called "CivicSphere NG", a nonpartisan voter information and civic reporting tool for Nigeria. Mobile first, large touch targets (minimum 48px), high contrast, readable at large text sizes, works with a screen reader (proper headings, labels, aria attributes, visible focus), and respects "prefers-reduced-motion". Colour palette: deep green (#0B6B3A) and white with an amber accent; also provide a high-contrast and large-text toggle in settings.
Create: (1) an app shell with a bottom navigation bar with 5 tabs: Ask, My unit, Report, Rumours, Reviewer; (2) a language picker on first launch and in the header with 5 big buttons: English, Pidgin (pcm), Hausa (ha), Yoruba (yo), Igbo (ig), saved in memory state and localStorage; all labels go through a small i18n dictionary file so other languages can be filled in later (fill English now, use the English text as fallback); (3) an API client module that reads `import.meta.env.VITE_API_BASE_URL`, exposes typed functions for every endpoint in the attached contract, and shows a friendly error banner on network failure; (4) a persistent footer notice: "Prototype for the #AI4Elections Hackathon. Uses simulated data. Not an official INEC service."; (5) a service worker and web manifest so the app installs and its shell loads offline. Do not build the screens yet beyond placeholders.

## Prompt 2: Ask (Voter Assistant)
Build the "Ask" screen. A large text box with a send button and 5 starter chips ("Where can I vote?", "What do I need to vote?", "What is BVAS?", "How do I get a new PVC?", "Where do I see results?"). On submit call POST /v1/ask with the text and the selected language (and `pu_id` if the user selected a unit in "My unit"). Show the result as a card:
- if status is "answered": the answer text in large type, a clearly visible "Source" block with the `citation` and `source_date`, and a "Draft translation, not yet reviewed by a native speaker" badge when `answer_review_status` is "draft_needs_review";
- if status is "abstained": a calm neutral card with the returned text and a button "Open INEC official channels" (link to https://cvr.inecnigeria.org); never hide or retry; show the reason in small text under a "Why?" disclosure;
- if status is "handoff": a card with buttons to the Rumours or Report screen depending on `module`;
- if the response has `advisories`, show them as colour-coded notices above the answer (climate = blue, access = amber, verification = red) with an icon and text, never colour alone.
If `audio_url` is present show a large "Play audio answer" button that plays `VITE_API_BASE_URL + audio_url`. Keep the last 5 questions in memory only.

## Prompt 3: My unit (polling-unit finder and the spine)
Build the "My unit" screen: three dependent dropdowns State, then LGA, then Ward using GET /v1/geo/states, /geo/lgas?state=, /geo/wards?lga=, then a list of units from GET /v1/units?ward=. Each unit card shows the id, settlement, registered voters, distance to LGA HQ, and badges for accessible venue (yes/no), grid power, network coverage and climate risk. A prominent banner says "Simulated data from the organiser pack, not real INEC units". Selecting a unit stores it as the active unit used by Ask, Report and Rumours, and opens a detail panel using GET /v1/units/{pu_id}/spine showing advisories and the open review items for that unit (module, priority, summary). Add a link "Find my real polling unit" to https://cvr.inecnigeria.org/pu.

## Prompt 4: Report a problem (offline first)
Build the "Report" screen as an offline-first form. Fields: category dropdown (queue_management, logistics_delay, intimidation, positive_practice, accessibility_barrier, equipment_failure, information_gap, shown with friendly translated names), short description (max 1000 characters), "I have photo evidence" checkbox (no upload in this version), the active unit (required). Anonymous by default: do not ask for name or phone and show a note "We do not collect your identity".
Offline behaviour: on submit, generate a UUID `operation_id`, save the operation in IndexedDB immediately (never lose data), show it in a "Waiting to send" list with a pending badge, and try to send. A sync function POSTs all pending operations to /v1/sync with a random persistent `client_id`, removes operations that come back in `accepted` or `duplicates`, stores the returned receipts, and retries automatically when the browser goes online (listen to the "online" event, retry on app open and every 30 seconds while pending). Show an online/offline indicator in the header. Show the receipt number and the delete code after sending (store both with the receipt, tell the user to keep them), add a "Delete my report" button that calls POST /v1/report/delete, and state on the screen: "Reports are anonymous and are not sent to INEC." Receipts screen: list receipt codes and for each call GET /v1/receipt/{code} to show its status (received, under review, handled) with a progress indicator, so people see someone acted.

## Prompt 5: Rumours (Claim Desk)
Build the "Rumours" screen. A form with: message text (max 500), language, channel dropdown (whatsapp, facebook, x_post, sms, other), "contains an image or audio" checkbox, a "how widely has it spread" slider 0 to 100, and the active unit (optional). Submit to POST /v1/claim. Show the response as: "Sent to a fact-checker for review" with the priority as a labelled bar, the list of similar previously reviewed claims (text label and similarity) and the note. Never present `suggested_label` as a verdict: show it only as "Looks similar to claims reviewed as: false" in small text. Add guidance text: "Do not forward unverified messages. Check with INEC's official channels."

## Prompt 6: Reviewer dashboard
Build the "Reviewer" screen. At the top an input "Reviewer key" (password field) kept only in React memory, never in localStorage or code; all admin calls send it as header X-API-Key. Sections: (1) Queue: GET /v1/queue with filters (module, status) and counts per module as tabs; each item shows id, module, unit, priority bar, summary; a detail drawer with three buttons Confirm, Dismiss, Needs follow-up and a note field calling POST /v1/queue/{id}/resolve; (2) Result checks: a button "Scan results" (POST /v1/result/scan) showing the summary (units flagged, alerts per 1000, watchlist) and a table from GET /v1/result/flags?priority=high with the explanation and the "benign explanations" list shown for every flag, with the text "Flags are prompts for review, not accusations"; also a small form calling POST /v1/result/check for one result sheet; (3) Shield: a card calling GET /v1/verify-chain showing a green "Chain intact, N entries" or a red "Tampering detected at entry X" state, with a Refresh button. If the key is wrong show a clear message on 401.

## Prompt 7: Voice, audio and haptics
Add voice and haptics. (1) On the Ask screen add a large round "Hold to talk" button using the MediaRecorder API: record while pressed, upload with POST /v1/voice/ask as multipart form (audio, language, pu_id); show a pulsing "Listening..." state with text (not colour only). If the API returns 503 stt_disabled or the browser has no microphone, hide the button and show only the text box. (2) Show the returned `transcript` and, when `confirm_transcript` is true, ask "Did we hear you correctly?" with Yes and Edit buttons before showing the answer. (3) Play `audio_url` automatically for answers when "Read answers aloud" is on in settings (default on for older-adult mode). (4) Haptics with navigator.vibrate when supported: one short pulse (60ms) on success, two short pulses on a receipt, one long pulse (300ms) on error, with a settings toggle. (5) An "Easy mode" toggle in settings: larger text, only the Ask and Report tabs, simplified wording, audio on.

## Prompt 8: polish and demo mode
Do a final pass: run through the screens for accessibility (labels, focus order, contrast, touch targets, screen reader names), add loading skeletons, empty states and error states, and make sure the app shell works offline. Add a "Demo" page (hidden link in the footer) that shows the cross-module flow in one screen: pick unit SIM-00001, send a rumour about it, show the unit's advisories updating, send a report, show the one review queue with items from different modules, resolve the claim as a reviewer and show the advisory disappear and the receipt change to handled. Keep all calls on the real API.

Prompt 9: Fix the core flows

Fix these in the existing app. Do not redesign screens in this step.

1. Receipt page stuck on "Loading...": after a report is submitted, call GET /v1/receipt/{code}. When it returns, show the status. On 404 show "We have not found this receipt yet. Try again in a minute." On network failure show a Retry button. Never show a spinner for more than 10 seconds.

2. Hold to talk on the Ask screen: keep it visible. Record with MediaRecorder while pressed and send to POST /v1/voice/ask as multipart form (audio, language, pu_id). Under the button show: "Voice is transcribed by YarnGPT, a third-party service. Hold the button and speak for at least 2 seconds."
- 503 stt_disabled: show "Voice is not available right now. Type your question below."
- 422: show "We could not hear that clearly. Try again or type your question."
- Success: show the transcript in a box titled "We heard". If confirm_transcript is true, ask "Did we hear you correctly?" with Yes and Edit buttons. Yes shows the answer. Edit puts the transcript in the text box for the user to correct and send.

3. Keep the footer notice and the "Simulated data" labels on every unit card.

Test: submit a report and open its receipt. Hold to talk and say "Where can I vote?" in English.

Prompt 10: Help me (guided, voice-first home)

Add a "Help me" screen as the first tab and make it the default screen. It is a step-by-step guide for older people and people with disabilities. It works with taps or speech.

One question per screen, with a progress line ("Step 2 of 4"), a Back button and a Repeat button:
1. Greeting in the chosen language: "Hello. I will help you step by step. Tap an answer or hold the button and speak."
2. "Which state are you in?" Large buttons from GET /v1/geo/states, with a search box.
3. "Which local government?" Large buttons from GET /v1/geo/lgas?state=.
4. "What do you want to do?" Five large buttons, each with an icon and text: Check my polling unit, Ask a question, Report a problem, Check a rumour, Track my report.

Speech on every step: Hold to talk records audio and sends it to POST /v1/voice/transcribe (multipart: audio, language). It returns {"transcript"}. Match the transcript against the visible options, ignoring case, accents and punctuation. On one clear match, say "Did you say [option]?" with Yes and No buttons. If there is no clear match, say "Please tap one of these." Never pick an option without the user confirming it.

After step 4, save state, LGA and the chosen action in localStorage and go to the matching screen with state and LGA already filled in. "Ask a question" opens Ask with the microphone ready.

Read each question aloud with the browser's speech synthesis when "Read aloud" is on (on by default in Easy mode). If no voice is available for the language, show the text only.

All prompts and options are fixed wording. Never generate free text.

Prompt 11: Reviewer reports queue and where to report

Add a "Reports" tab to the Reviewer screen, next to Queue, Result checks and Shield. Use the Reviewer key the same way: kept in memory only, sent as header X-API-Key, never stored.

1. List reports from GET /v1/queue?module=observe&status=open. Each item has id, pu_id, priority, summary, receipt, category and report_status. Show the receipt code, category name, unit, priority bar and a status badge with text (Received, Under review). Filters: category and unit.
2. Opening a report shows the summary and receipt. Two buttons:
- "Mark under review" calls POST /v1/queue/{id}/resolve with {"decision":"needs_followup","note":...}. The item stays in the list and the badge changes to Under review.
- "Mark handled" calls the same endpoint with {"decision":"confirmed","note":...}. The note is required. The item leaves the open list.
Above the note field show: "Write only what is safe for the public to read. Do not include names or personal details."
3. Show a tab "Handled" that lists GET /v1/queue?module=observe&status=resolved.
4. Wrong key: show "Reviewer key not accepted."

On the Report screen, add a card titled "Where to take a serious problem":
- A link to INEC's official contact page: https://inecnigeria.org/contact-us/
- Text: "CivicSphere NG does not send reports to the police or security agencies. If you are in danger, contact your local police station. You can take your receipt code to any official channel."
Do not add any phone numbers.

Prompt 12: Track my report

Build a "Track my report" screen, reachable from the Report screen and from Help me.

Input: a receipt code, or pick from the receipts saved on this device.

For each receipt call GET /v1/receipt/{code}. It returns receipt, status (received, under_review, handled), category, severity and received_at. Show a three-step progress line: Received, Under review, Handled. Each step has text and an icon, not colour alone. Announce the current step to screen readers. Show the received date.

When handled, show: "A reviewer has looked at your report and marked it handled."

Show a "Delete my report" button that calls POST /v1/report/delete with the receipt and the saved delete code. Before deleting, ask "This removes your report and cannot be undone. Delete?"

Empty state: "No reports on this device yet. You can send one from Report a problem."
Error state: "We could not check this receipt. Try again." with a Retry button.

Prompt 13: Design pass

Apply one visual system across the whole app. Keep all behaviour and API calls the same.

Look and feel: calm, civic and warm. Not corporate or political. No gradients, decorative shapes or stock images. No party colours or symbols.

Colours:
- Background #FBF8F1 (warm cream), cards #FFFFFF
- Primary #0B6B3A (deep green) with white text on buttons
- Accent #E0A100 (amber) only for highlights, with dark text #1A1A1A on it
- Text #1A1A1A
- Advisories keep their colours (blue climate, amber access, red verification) and always have an icon and text
Every text and background pair must meet WCAG AA contrast.

Type: Noto Sans for all text, so Hausa, Yoruba and Igbo characters (ɓ ƙ ẹ ọ ṣ ị ụ) display correctly. Body 20px, headings 28 to 36px. Minimum touch target 56px. Lines under 65 characters.

Components: cards with 16px corners and one thin border, no heavy shadows. Icons always have text labels. Bottom navigation with at most five tabs: Help me, Ask, Report, Rumours, More (More holds My unit, Track my report, Reviewer and Settings). The Hold to talk button is a large round button (at least 88px) in the primary colour, with "Hold to talk" written under it and a "Listening..." label while recording.

Easy mode and high contrast use these same tokens. The layout must work at 200% zoom with no sideways scrolling.

Replace technical words with plain ones everywhere, for example "your report" instead of "operation" and "place to vote" instead of "polling unit" where it reads naturally.

Voice update. The API can now transcribe on our own server when the outside service is down, which takes up to 20 seconds. Voice responses now include "stt_engine" ("yarngpt" or "naijavox").

1. Voice requests (/v1/voice/ask and /v1/voice/transcribe) must wait up to 60 seconds before timing out.
2. If no reply after 5 seconds, show a new key voiceSlow under the button:
   en: "Still working. Our own server is listening to your recording; this can take up to 20 seconds."
   pcm: "We still dey work. Our own server dey listen your recording; e fit take reach 20 seconds."
   ha: "Har yanzu muna aiki. Sabar mu tana sauraron rikodin ɗinka; zai iya ɗaukar har daƙiƙa 20."
   yo: "A ṣì ń ṣiṣẹ́. Sáfà wa ń gbọ́ ohùn rẹ; ó lè gba tó ìṣẹ́jú-àáyá 20."
   ig: "Anyị ka na-arụ ọrụ. Sava anyị na-ege ndekọ olu gị; ọ nwere ike were ruo sekọnd 20."
3. When stt_engine is "naijavox", show a small note under the transcript, new key sttLocal:
   en: "Transcribed on our own server" | pcm: "Na our own server write am" | ha: "An rubuta a sabar mu" | yo: "A kọ ọ́ sórí sáfà wa" | ig: "E dere ya na sava anyị"
4. Change the holdToTalkHint text in all languages to:
   en: "Voice is transcribed by YarnGPT, a third-party service. If it is unavailable, our own server transcribes it instead (slower). Hold the button and speak for at least 2 seconds."
   pcm: "YarnGPT, another company, dey turn your voice to writing. If e no dey work, our own server go do am (e go slow small). Hold the button talk for at least 2 seconds."
   ha: "YarnGPT, wani kamfani daban, ne ke rubuta muryarka. Idan ba ya aiki, sabar mu za ta rubuta (a hankali). Danna maɓallin ka yi magana na aƙalla daƙiƙa 2."
   yo: "YarnGPT, ilé-iṣẹ́ míràn, ló ń kọ ohùn rẹ sílẹ̀. Tí kò bá ṣiṣẹ́, sáfà wa yóò kọ ọ́ (díẹ̀díẹ̀). Di bọ́tìnnì mú kí o sọ̀rọ̀ fún ìṣẹ́jú-àáyá 2 ó kéré tán."
   ig: "YarnGPT, ụlọ ọrụ ọzọ, na-ede olu gị. Ọ bụrụ na ọ naghị arụ ọrụ, sava anyị ga-ede ya (nwayọọ). Jide bọtịnụ ma kwuo okwu ma ọ dịkarịa ala sekọnd 2."
5. Always respect confirm_transcript from the API (it is now also true for every language when stt_engine is "naijavox").
Do not change any other dictionary text.