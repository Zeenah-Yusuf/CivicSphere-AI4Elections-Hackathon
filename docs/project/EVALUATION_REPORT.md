# Evaluation Report: CivicSphere NG

## 1. Objective and success criteria

From the Track 3 brief: answer accuracy against approved sources, zero unsupported answers, per-language quality with native-speaker sign-off, a WCAG audit, usability tests with real users, and working on low-end phones. Our targets:

| Criterion | Target |
|---|---|
| Wrong answers (Voter Assistant) | 0 on every set |
| Correct answers or correct refusals | At least 90% per language |
| Voice end-to-end | Correct answer in all 5 languages |
| Voice speed | 15 s or less for a 6 s clip |
| Pidgin word error rate | About 30% or better |
| Most severe reports (3 to 4) | Recall of at least 0.8 |

## 2. Test data

| Set | Source | Size | Split and leakage checks |
|---|---|---|---|
| Voter dev | Team | 18 (en, pcm) | Used to choose thresholds |
| Voter test | Team | 17 (en, pcm) | Used in the sweep, so not fully held out |
| Voter third set | Language reviewers | 60 (ha, yo, ig) plus 25 (en, pcm) | Written without seeing scores; scored once; no tuning afterwards |
| Voice clips | Team recordings | 40 (8 questions in 5 languages) | Not used to tune anything except the term-correction list |
| Claims | Organiser pack | 300 | Split by template so test wordings are unseen |
| Results | Organiser pack | 900, plus 42 injected anomalies; 180 held out with 10 labelled anomalies | Held-out labels never used for training |
| Incident reports | Organiser pack | [TO FILL] | Held-out split |

## 3. Baselines

- Voter Assistant: the earlier TF-IDF retrieval prototype (threshold 0.12) had no formal evaluation and no support for Hausa, Yoruba or Igbo. [TO FILL: run `eval_voter` with TF-IDF if time allows]
- Voice: NaijaVox-2.0 locally (12.2 to 15.3 s per English clip; crashed on Pidgin without a language code) and small Whisper (failed: unreadable Pidgin and Igbo output and runs of over 100 s).
- Claim Desk: random split (100% accuracy, inflated by template leakage) versus template split (0.46).
- Triage: category majority.

<!-- update 9 Dec 2026: before 4. Results -->
### Label corrections before scoring (9 December 2026)

Before the third set was scored, 15 expected labels were corrected because they pointed to the wrong entry (for example "When is the presidential election?" pointed to CS-001). The question writers approved each change. A test writer then pointed out that the app had no answer for election dates, so CS-109 was added from INEC's revised timetable and the two date questions were labelled CS-109. All of this happened before scoring; CS-109's paraphrases were written without copying the test wording. The third set has 85 questions.

## 4. Results

### Voter Assistant

| Set | Correct | Wrong | Correct refusals | False refusals |
|---|---|---|---|---|
| Dev | 18/18 | 0 | included | 0 |
| Test | 17/17 | 0 | included | 0 |
| Third, English | [TO FILL] | [TO FILL] | [TO FILL] | [TO FILL] |
| Third, Pidgin | [TO FILL] | [TO FILL] | [TO FILL] | [TO FILL] |
| Third, Hausa | [TO FILL] | [TO FILL] | [TO FILL] | [TO FILL] |
| Third, Yoruba | [TO FILL] | [TO FILL] | [TO FILL] | [TO FILL] |
| Third, Igbo | [TO FILL] | [TO FILL] | [TO FILL] | [TO FILL] |

Command: `python -m scripts.eval_voter third`.

### Voice

| Engine | Languages that worked | Time per clip | Notes |
|---|---|---|---|
| YarnGPT (chosen) | en, pcm, ha, yo, ig | 1.3 to 3.0 s | 1 of 17 clips rejected (1.79 s, under the 2 s minimum); fixed with padding |
| NaijaVox fallback (Axiveri/NaijaVox-2.0, int8, on our server) | en, pcm, ha, yo, ig | 11.2 to 16.0 s | Used automatically when YarnGPT fails. 7 test clips: 5 correct answers, 2 safe refusals (en, yo), 0 wrong |
| Whisper small, int8 on CPU | en only usable | 4.5 to 150 s | Hallucination loops; Igbo not supported |

End-to-end through the live API after padding: **8 of 8 clips returned the correct answer**, covering all five languages (CS-002 in en, pcm, ha, yo, ig; CS-004 in ha; CS-006 in yo; CS-008 in ig).

Word error rate on all 40 clips: [TO FILL from `python -m scripts.spike_yarn 40`].

| Language | WER | Correct answer end-to-end |
|---|---|---|
| English | [TO FILL] | [TO FILL]/8 |
| Pidgin | [TO FILL] | [TO FILL]/8 |
| Hausa | [TO FILL] | [TO FILL]/8 |
| Yoruba | [TO FILL] | [TO FILL]/8 |
| Igbo | [TO FILL] | [TO FILL]/8 |

### Other modules

| Module | Result |
|---|---|
| Claim Desk | 0.46 accuracy at full coverage on unseen templates; 1.00 accuracy on about 32% of claims at similarity 0.80 (small sample) |
| Result Checker rules | Precision 1.00, recall 1.00 on 42 injected anomalies |
| Result Checker watchlist | Precision 0.20, recall 0.80, F1 0.31 on 180 held-out results (10 anomalies) |
| Report triage | Accuracy 0.56; recall 0.83 on severity 3 to 4 |
| Evidence log | An edited entry is detected at its exact position (`verify_chain`) |
| Automated tests | 15 of 15 pass (unit and integration) |

## 5. Human-in-the-loop impact

- Result Checker: [TO FILL: alerts per 1,000 results from `/v1/result/scan`].
- One queue across modules, sorted by priority, so reviewers see the most severe items first.
- Reporters see status and the reviewer's note, so reviewers do not need to contact anyone.
- [TO FILL: time to review 20 queue items in the demo]

## 6. Robustness

- **Paraphrase:** variants per language; the third set tests unseen wordings.
- **Code-switching and spelling:** Hausa transcripts drop hooked letters (zabe for zaɓe) and still retrieved the right answer in tests.
- **Mishearings:** "BVAS" was transcribed as "beavers" by both engines; corrected by a term list.
- **Short audio:** padded to 2.5 s.
- **Adversarial input:** prompt-injection attempts are refused; there is no generative model to hijack.
- **Low bandwidth:** reports queue offline and sync later; idempotent sync tested with duplicate sends.

## 7. Usability and accessibility testing

[TO FILL]
- Participants: 10 consenting people, including at least 2 with a disability and 2 older adults.
- Tasks: find your polling unit by voice; ask "what do I need to vote?"; report a problem; track the report.
- Measures: task success, time, errors, comments.
- WCAG 2.2 AA audit: tool used, issues found, fixes.

## 8. Failure cases

| Case | What happened | Fix |
|---|---|---|
| English-only re-ranker | Rejected Pidgin and short questions | Removed |
| Output guardrail | Blocked "vote for the polling unit" as partisan | Narrowed the pattern |
| Claim Desk random split | 100% accuracy from template leakage | Split by template |
| Pidgin clip of 1.79 s | YarnGPT rejected it | Server-side padding |
| "BVAS" in speech | Heard as "beavers" | Term correction before retrieval |
| Local speech models | Too slow or failed in 3 languages | Hosted speech-to-text first; NaijaVox kept as an on-server fallback |
| NaijaVox crashed on Pidgin | No Pidgin language code | Use the English code for Pidgin; any language without a code falls back to English |
| "BVAS" heard as "vivas" by NaijaVox | Mishearing | Added to the term correction |
| NaijaVox English transcript "Wear canai board" | Poor English accuracy | Safe refusal; transcript confirmation is always shown for on-server transcripts |

## 9. Reproducibility

```bash
cd backend
python -m scripts.eval_voter dev
python -m scripts.eval_voter test
python -m scripts.eval_voter third
python -m scripts.sweep_voter
python -m scripts.eval_claims
python -m scripts.eval_results
python -m scripts.train_triage
python -m scripts.verify_chain verify
python -m scripts.spike_yarn 40     # needs voice_test/ clips and YARNGPT_API_KEY; spends credits
python -m pytest
```

Environment: Python 3.12; Ubuntu 24.04 (ARM, 4 cores, 23 GB) and Windows 11. Seeds fixed in the organiser generator and in training scripts. Runtime: about 4 minutes for the test suite on a laptop.

## 10. Conclusion and next steps

Retrieval with abstention gave zero wrong answers on our sets, and voice now works in all five languages within about 3 seconds. The honest measure is the third set [TO FILL: summary once scored]. To validate in a real setting we would need: the corpus re-checked against current law, many more speakers per language, real-user testing with partners, a security review, and per-reviewer accounts.
