# Safety, Privacy and Limitations Statement

## 1. Compliance with hackathon rules

- [x] No live or institutional system accessed or tested. We link to INEC's public pages; we never call or test INEC systems.
- [x] Only synthetic, public or authorised data: organiser synthetic pack, public INEC documents, and translations and voice recordings by consenting team members.
- [x] Nonpartisan; no persuasion or microtargeting. Output guardrails block partisan wording.
- [x] Human oversight for consequential decisions: one review queue; the system never declares, decides or sanctions.

## 2. Risk register

| Risk | Who could be harmed | Likelihood | Impact | Mitigation | Residual |
|---|---|---|---|---|---|
| False positive (wrong answer given confidently) | Voters | Low | High | Retrieval only; threshold and margin; decoys; citations; refusal points to INEC | Low |
| False negative (valid question refused) | Voters | Medium | Low | Paraphrase variants per language; refusal gives the official channel | Low |
| Outdated guidance (2023 procedures) | Voters | Medium | High | Every answer shows its source and date and says "confirm for the 2027 election"; re-check against the 2026 Act before use | Medium until re-checked |
| Bias against a language or accent | Speakers of Hausa, Igbo, Pidgin; older voices | Medium | Medium | Native-speaker review; transcript confirmation in ha, yo, ig; typing always available | Medium |
| Rumour flag mistaken for a verdict | Public, people named in rumours | Low | High | App never shows a verdict; reviewer decides | Low |
| Result flag read as an accusation | Polling officials, candidates | Low | High | "Flags are prompts for review, not accusations"; benign explanations on every flag | Low |
| Privacy breach or re-identification of a reporter | Reporters | Low | High | No identity collected; k = 5 suppression; delete codes; HTTPS | Low; free text can still contain personal details |
| Voice audio retained by a third party | Voice users | High (by design of the provider) | Medium | On-screen notice; typing alternative; no audio stored by us; on-server NaijaVox can be made the first engine so audio stays on our server | Low to medium |
| Read-aloud not available in every language | Users who cannot read well | High on laptops and many phones | Medium | Read-aloud uses only the voices installed on the device and stays silent rather than reading in the wrong language; the text stays on screen; speaking questions still works in all five languages | Medium |
| Someone is in danger at a polling unit | Voters, observers, reporters | Low to medium | High | The Report screen shows a tappable line to call 112, Nigeria's national emergency number (the app sends nothing); intimidation reports always get severity 3 or more; 3 or more open reports from one polling unit within 2 hours move to the top of the reviewer queue with a cluster label. A reviewer decides every action: nothing is escalated automatically and no location is shared, because both could be faked or expose reporters | Medium |
| Reviewer note exposes someone | People named in a note | Low | High | Warning above the note field: notes are public | Low |
| Misuse by bad actors (flooding, fake reports) | Reviewers, a targeted unit | Medium | Medium | Rate limits; human review; reports never acted on automatically | Medium |
| Adversarial manipulation (prompt injection) | Voters | Low | Low | No generative model; injection detection refuses | Very low |
| Over-reliance by users | Voters | Medium | Medium | "Not an official INEC service" on every screen; links to official channels | Medium |
| Admin key leaked | All records | Low | High | Key only in reviewer's memory and server env; rotation documented | Medium (single shared key) |

## 3. Privacy and data protection

- **Personal data collected:** none by design. Reports contain a category, description, polling unit and time. Questions are stored only as keyed hashes in the evidence log. We do not store audio.
- **Lawful basis and consent:** the prototype uses synthetic data. Team members who recorded voice clips and reviewed translations agreed to it. Everyone who recorded voice clips or took part in testing agreed to it; the team keeps that record.
- **Minimisation:** no names, phone numbers, emails, voter ID numbers, device IDs or location tracking.
- **Retention and deletion:** reporters can delete their report with the delete code. Reports, photos and the evidence log of this deployment will be deleted 30 days after the Grand Finale (27 January 2027).
- **Access control:** reviewer actions need the admin key; the key is never stored in the browser.
- **Anonymisation:** k-anonymity with k = 5 on public summaries; keyed hashes in the log.
- **Third parties:** YarnGPT receives voice audio. Its API documentation says uploaded audio may be kept for up to 12 months, while its privacy policy says content is kept only as long as needed. Because these two statements differ, the app tells users before they use voice that audio goes to YarnGPT, offers typing instead, and NaijaVox on our own server can be made the first choice. Neon hosts the database; Microsoft Azure hosts the web app and API (one virtual machine in South Africa North); Oracle Cloud (API) and Cloudflare (web app) run backup copies.

<!-- update 9 Dec 2026: before 4. Known limitations -->
### Photo evidence safeguards (added 9 December 2026)

- Photos are optional. The screen tells people not to photograph faces, ballot papers or anyone's voter card (photographing a ballot paper is not allowed).
- Location, camera and other metadata are removed on the server; photos are resized and re-encoded.
- Only reviewers with the admin key can see photos; they are never public and never sent to the police or security agencies.
- Photos are deleted when the reporter deletes the report.
- During the hackathon, demo and usability tests use staged test photos only (no real people), in line with the synthetic-data rule.

### Look up the law (added 2 January 2027)

- The page shows sections of the Electoral Act 2026 word for word, with the section number, its Part and a link to the PDF page. No AI writes, summarises or rewords anything on it.
- Each result is labelled "Official text, not an approved answer". Plain answers in the five languages stay on the Ask screen.
- Below a score cut-off (`LAW_MIN_SCORE`) nothing is shown, and the person is pointed to the full Act instead of a weak match.
- Partisan questions are refused here as on Ask. Questions are stored only as keyed hashes in the evidence log.
- The Act is published in English, so its text is shown in English; the page's labels are translated by the native-speaker reviewers. INEC's Regulations and Guidelines 2026 are not included yet: our copy is a scan, and text recognised from a scan could misquote the law until it is proofread.

## 4. Known limitations

- Synthetic data only: performance on real units, results, reports and rumours is unknown.
- The approved corpus is small (8 core questions plus extra entries) and cites the 2023 procedures.
- The Voter Assistant's thresholds were tuned on team-written sets; the independent third set is the honest measure.
- Voice uses a third-party service first. If it fails, our on-server fallback takes over but is slower (11 to 16 s) and less accurate in English and Yoruba; the user always confirms its transcript, and can type instead. Accuracy drops with noise, strong accents and very short clips.
- Hausa and Igbo transcripts are less exact than English and Yoruba.
- The Claim Desk is weak on new wordings (0.46 accuracy at full coverage).
- The Result Checker's rules were written knowing the injected anomaly types; the statistical watchlist has many false alarms (precision 0.20).
- Report triage is at the ceiling of its labels (accuracy 0.56).
- Accessibility advisories are rules on synthetic data, not forecasts.
- One shared reviewer key; no per-reviewer accounts or audit identity.
- The app shell works offline, but questions and voice need a connection.
- Usability: informal pilot only (7 people, team and friends). WCAG audit: see the evaluation report.

<!-- update 9 Dec 2026: before 5. Conditions for further testing -->
- Faces in photos are not blurred automatically; people may appear in evidence photos. Automatic face blurring is a next step.
- Photos are stored on one VM disk; there is no separate encryption or backup for them.
- Page suggestions use keyword rules; they can miss unusual wording or dialects. They only suggest a screen; the person decides.

## 5. Conditions for further testing

- Written approval from INEC or a partner organisation before any public pilot.
- Corpus re-checked against the 2026 Electoral Act and 2027 guidelines by a legal or electoral expert.
- Independent security review, including the admin key model and the evidence log.
- Legal review under the Nigeria Data Protection Act 2023, including the YarnGPT data terms.
- Per-reviewer accounts and audit identity.
- Usability testing with at least 30 users per language, including older adults and people with disabilities.
- Voice evaluation with at least 50 speakers per language in realistic noise.
- A data-sharing agreement for any real reports.

## 6. Statement

"This prototype is not approved for operational electoral deployment."

Signed: Zeenatudeen Yusuf, Lead Engineer, on behalf of team Nexus SafeSphere, 15 December 2026