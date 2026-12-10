# Methodology

## 1. Approach

We chose **retrieval over generation**. The Voter Assistant never writes new text. It matches a question to an approved answer and returns that answer with its citation, or it abstains. This meets the Track 3 target of zero unsupported answers by design, rather than hoping a model behaves.

Every other module follows the hackathon rule that tools flag, assist or inform. Claims, result flags and reports all go to one human review queue. Nothing is published, sent or decided automatically.

## 2. Modules and methods

| Module | Track | Method |
|---|---|---|
| Voter Assistant | 3 | Multilingual sentence embeddings (BAAI/bge-m3) over approved answers, their paraphrase variants and out-of-scope decoys. Cosine similarity with a threshold (0.70) and a margin rule (0.03) measured against real entries only. Abstains on decoy hits, low similarity or ambiguity. Input and output guardrails block prompt injection and partisan or unsafe output. |
| Voice | 3 | Browser recording, converted on the server to 16 kHz mono WAV, padded to at least 2.5 s, transcribed by YarnGPT's speech-to-text API. Common mishearings of election terms are corrected (for example "beavers" to "BVAS"), then the text goes through the same retrieval. Hausa, Yoruba and Igbo transcripts are shown to the user to confirm before an answer. |
| Help me (guided flow) | 3 | Fixed questions with large buttons. Spoken choices are transcribed and matched against the visible options, and the user confirms the match. |
| Claim Desk | 1 | Nearest previously reviewed claim by text similarity (threshold 0.80), plus a priority score from spread and media flags. Shows similar claims, never a verdict. |
| Result Checker | 2 | Five transparent rules (sum mismatch, digit transposition, accredited voters exceeding registered, suspicious round numbers, duplication from a neighbouring unit), plus an Isolation Forest watchlist at low priority. Every flag lists benign explanations. |
| Observe (reports) | 5 | Offline queue on the phone, idempotent sync, receipt and delete code, severity triage (calibrated TF-IDF and logistic regression), k-anonymity (k = 5) on public summaries. |
| Review queue | all | One queue across modules, sorted by priority. Decisions: under review, confirmed (handled) or dismissed. For reports, the reviewer's note is shown to the reporter. |
| Shield | 4 | Append-only evidence log, each entry hash-chained to the previous one with keyed hashes, with a verify endpoint that names the first broken entry. |
| Accessibility advisories | cross | Rule-based scores from venue access, grid power, network and distance. Advisory only, not a forecast. |

## 3. Data used

- Organiser synthetic pack (`data/synthetic/`).
- An approved answer corpus written by the team from public INEC documents, with citations and dates.
- Translations and test questions from the team's native-speaker reviewers.
- 40 recorded voice clips (8 questions in 5 languages) read by team members who agreed to it. Not published.

See `DATASHEET.md`.

## 4. Evaluation method

- **Voter Assistant:** development and test question sets used to choose thresholds, then an **independent third set** written by the language reviewers, scored once with no tuning afterwards. We count correct answers, wrong answers and correct refusals. A wrong answer is the most serious error.
- **Voice:** recorded clips with reference transcripts. Word error rate per language, time per clip, and end-to-end correct answers through the live API. We compared three engines: NaijaVox (local), a small Whisper model (local) and YarnGPT (hosted).
- **Claim Desk:** split by claim template, so the test set contains wordings the system has never seen. A random split scored 100% only because templates leaked between train and test.
- **Result Checker:** rules on injected anomalies, and the statistical watchlist on the organiser's held-out anomaly labels.
- **Report triage:** held-out incident reports, with recall on the most severe reports as the main metric.
- **Usability:** an informal pilot with seven consenting people (team and friends) on their own phones; a formal study with older adults and people with disabilities is a next step.

Results: `EVALUATION_REPORT.md`.

## 5. Human review of content

- Answers and citations: checked by Precious Kulutuye against INEC sources.
- Hausa and Yoruba: native-speaker validation by Habibat Oyiza Yusuf.
- Igbo: a native speaker who asked not to be named, coordinated by the lead engineer.
- Pidgin: the lead engineer (Zeenatudeen Yusuf).
- Content not yet reviewed is shown with a "Draft translation" label.
- Review rounds: interface text; About page and voice consent; answers after the source check; photo text. When an English answer changed, its four translations were redrafted and reviewed again before being marked approved.
