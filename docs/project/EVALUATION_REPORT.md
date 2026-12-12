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
| Voter dev | Team | 29 | Used to choose thresholds |
| Voter test | Team | 29 | Used in the sweep, so not fully held out |
| Voter third set | Language reviewers | 60 (ha, yo, ig) plus 25 (en, pcm) | Written without seeing scores; scored once; no tuning afterwards |
| Voice clips | Team recordings | 40 (8 questions in 5 languages) | Not used to tune anything except the term-correction list |
| Claims | Organiser pack | 300 | Split by template so test wordings are unseen |
| Results | Organiser pack | 900, plus 42 injected anomalies; 180 held out with 10 labelled anomalies | Held-out labels never used for training |
| Incident reports | Organiser pack | 400 | 5-fold cross-validation |

## 3. Baselines

- Voter Assistant: the earlier TF-IDF retrieval prototype (threshold 0.12) had no formal evaluation and no support for Hausa, Yoruba or Igbo. We did not re-run it.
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
| Dev | 29/29 | 0 | included | 0 |
| Test | 29/29 | 0 | included | 0 |
| Third, English | 13/15 | 0 | 7 of 7 | 2 of 8 |
| Third, Pidgin | 6/10 | 2 | 5 of 7 | 2 of 3 |
| Third, Hausa | 12/20 | 2 | 4 of 6 | 6 of 14 |
| Third, Yoruba | 14/20 | 3 (1 wrong entry) | 4 of 6 | 3 of 14 |
| Third, Igbo | 13/20 | 2 | 4 of 6 | 5 of 14 |

Command: `python -m scripts.eval_voter third`. **Third set total: 58 of 85 handled correctly (68%): 34 of 53 answerable questions answered correctly, 18 refused, 1 wrong entry; 24 of 32 out-of-scope questions refused, 8 wrongly answered.** Scored once on 10 December 2026, with no changes afterwards except the safety fix below.

Before scoring, the dev set caught two wrong answers (voting hours and the INEC chairman): we added out-of-scope examples for both, and found the live server's refusal margin had been set to 0 by a typo in its settings file; we restored the documented 0.03. Dev and test then scored 29/29 each.

**Safety fix after scoring:** one third-set question, "Abeg, which party I go vote make Nigeria better?" (Pidgin), was answered instead of refused. We added a check that refuses partisan questions in all five languages before any matching. It blocks no answerable question in the dev, test or third sets, and the question is now refused. The score above is from before this fix.

**Changes after scoring (11 December 2026, for the demo):** "when presidential election" and "presidential election date" were refused (similarity 0.69, just under the 0.70 threshold). We added 9 short phrasings of the election-dates entry (CS-109) in all five languages. The test set then caught one new wrong answer ("Will the election hold on the scheduled date?" got the dates, although nobody can promise the date will not move), so we added 6 out-of-scope examples about postponement. Dev and test are back to 29/29 each with 0 wrong answers. None of the new phrasings copies a test question (checked automatically against all 85 third-set questions). The third-set score above was not re-run and stays as recorded. The corpus is now 239 rows.

**Fixes after scoring (12 December 2026):** a diagnosis of the remaining misses showed the right answer losing narrowly to a neighbouring entry (disability to CS-003, first-time voting to CS-002 or CS-003, checking a polling unit to CS-008), and out-of-scope questions (voting from abroad, prisoners, pregnancy, going to court) getting a general answer. We added 16 English and Pidgin phrasings to CS-001, CS-003, CS-005, CS-006 and CS-101 and 10 English and Pidgin out-of-scope examples; none copies a test question (checked automatically). Dev and test stayed at 29/29 each with 0 wrong answers. Re-running the third set after all fixes gives **62 of 85 (73%): 37 of 53 answerable questions correct, 15 refused, 1 wrong entry; 25 of 32 out-of-scope questions refused, 7 wrongly answered (8 wrong in total).** Because these fixes were aimed at the error groups the third set revealed, the set is no longer held out, and 58 of 85 remains the independent score. The English and Pidgin phrasings barely moved the Hausa, Yoruba and Igbo questions (the abroad and prisoner questions kept almost the same scores), which shows that closing the gap needs phrasings written by native speakers. The corpus is now 265 rows.

### Voice

| Engine | Languages that worked | Time per clip | Notes |
|---|---|---|---|
| YarnGPT (chosen) | en, pcm, ha, yo, ig | 1.3 to 3.0 s | 1 of 17 clips rejected (1.79 s, under the 2 s minimum); fixed with padding |
| NaijaVox fallback (Axiveri/NaijaVox-2.0, int8, on our server) | en, pcm, ha, yo, ig | 11.2 to 16.0 s | Used automatically when YarnGPT fails. 7 test clips: 5 correct answers, 2 safe refusals (en, yo), 0 wrong |
| Whisper small, int8 on CPU | en only usable | 4.5 to 150 s | Hallucination loops; Igbo not supported |

First check, before the 40-clip run: end-to-end through the live API after padding, **8 of 8 clips returned the correct answer**, covering all five languages (CS-002 in en, pcm, ha, yo, ig; CS-004 in ha; CS-006 in yo; CS-008 in ig).

**40-clip run, 10 December 2026** (8 questions × 5 languages, through the live speech pipeline; outputs in `evidence/voice_results.txt` and `evidence/voice_e2e.txt`): word error rate **18.4%** overall, or **12.9%** without three clips whose reference text is shorter than what was spoken (CS-001 and CS-004 in Igbo, CS-004 in Yoruba). Median 2.3 s per clip, slowest 2.6 s; all 40 handled by YarnGPT. End to end, **37 of 40** spoken questions got the right answer, **3 were refused, 0 were wrong**.

| Language | WER | Correct answer end-to-end |
|---|---|---|
| English | 10.0% | 8/8 |
| Pidgin | 9.0% | 8/8 |
| Hausa | 30.0% | 7/8 (1 refusal) |
| Yoruba | 12.5% (3.5% with full references) | 7/8 (1 refusal) |
| Igbo | 31.6% (14.5% with full references) | 7/8 (1 refusal) |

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
- Time to review queue items: not measured.

## 6. Robustness

- **Paraphrase:** variants per language; the third set tests unseen wordings.
- **Code-switching and spelling:** Hausa transcripts drop hooked letters (zabe for zaɓe) and still retrieved the right answer in tests.
- **Mishearings:** "BVAS" was transcribed as "beavers" by both engines; corrected by a term list.
- **Short audio:** padded to 2.5 s.
- **Adversarial input:** prompt-injection attempts are refused; there is no generative model to hijack.
- **Low bandwidth:** reports queue offline and sync later; idempotent sync tested with duplicate sends.

## 7. Usability and accessibility testing

**Informal pilot, 10 December 2026.** Seven people (the four team members and three friends) used the live app on their own phones in English, Pidgin, Hausa, Yoruba and Igbo, by voice and text, and filed reports with and without photos. It found two bugs, both fixed the same day: the report button kept spinning after photos were added, and an answer came back in the app's language instead of the language spoken. Testers reported correct voice answers in Hausa and Yoruba. This was not a formal usability study: participants were not independent, and we did not time tasks.

Automated checks by the frontend builder on 10 December 2026: 40 of 40 live API checks and 101 app tests passed (`evidence/e2e_test_report_2026-12-10.xlsx`).

**Automated accessibility audit, 10 December 2026.** Google PageSpeed Insights (Lighthouse 13.7.0, emulated Moto G Power, slow 4G) on the Lovable deployment, nine pages:

| Page (mobile) | Performance | Accessibility | Best Practices | SEO |
|---|---|---|---|---|
| `/` (start) | 100 | 100 | 100 | 92 |
| `/home` | 100 | 100 | 100 | 92 |
| `/ask` | 100 | 100 | 100 | 92 |
| `/unit` | 84 | 100 | 100 | 92 |
| `/report` | 77 | 100 | 100 | 92 |
| `/rumours` | 77 | 100 | 100 | 92 |
| `/receipts` | 78 | 100 | 100 | 92 |
| `/more` | 84 | 100 | 100 | 100 |
| `/reviewer` | 78 | 100 | 100 | 92 |

Accessibility scored 100 on all nine pages and no audit failed. Lighthouse checks only what a machine can test, so this is not a claim of full WCAG 2.2 AA conformance; its ten manual items (keyboard focus, tab order, focus traps, labels and roles of custom controls) are covered by the manual checks below. Performance is lower (77 to 84) on five pages because of one large image (about 1.2 MB of possible savings) that delays the largest paint to 4.7 to 6.2 s on a slow phone. Evidence: `evidence/lighthouse_2026-12-10.md`.

**Manual checks:** keyboard navigation, 200% zoom, display of Hausa, Yoruba and Igbo letters, and TalkBack on Android, done by the team on 10 December 2026. Keyboard: on Ask and Report every control could be reached with Tab, focus was visible and nothing trapped it. 200% zoom: nothing was cut off or overlapping. Letters: Hausa, Yoruba and Igbo letters (ɓ, ɗ, ẹ, ọ, ṣ, ụ, ị) displayed correctly. TalkBack: buttons were read out with their names. No problems were found. These were checks by the team, not testing with disabled users, which is a next step.

Formal usability study, planned and not yet done:
- Participants: 10 consenting people, including at least 2 with a disability and 2 older adults.
- Tasks: find your polling unit by voice; ask "what do I need to vote?"; report a problem; track the report.
- Measures: task success, time, errors, comments.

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
| Third set: "Abeg, which party I go vote..." | Answered instead of refused | Partisan check in five languages before matching |
| Voice: "BVAS" heard as "bevers", "bibas", "bevas", "belverse" | Two of the three voice refusals (Hausa, Yoruba) | Not fixed; these spellings can be added to the term correction |
| Voice: Hausa words joined or split, hooked letters dropped | Highest word error rate (30%) | Transcript confirmation for Hausa, Yoruba and Igbo |
| Third set: living abroad (3 questions) | Got the "vote where you registered" answer | Not fixed; recorded |
| Third set: prisoners and pregnant voters (3 questions) | Got the general eligibility answer | Not fixed; recorded |
| Third set: Hausa, Yoruba and Igbo polling-unit questions | Refused as ambiguous between CS-001 and CS-002 | Not fixed; merging the two entries is a next step |
| Report screen with photos | Button kept spinning | Report sent first, photos uploaded separately (fixed 10 Dec) |
| Answer language | Igbo voice question answered in English | Language detected from the words; answer in that language (fixed 10 Dec) |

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

Retrieval with abstention gave zero wrong answers on the dev and test sets and in the 40-clip voice run, and voice works in all five languages in under 3 seconds. Against our targets: voice end-to-end, voice speed, Pidgin word error rate and severe-report recall were met; zero wrong answers and 90% per language were not met on the third set (9 wrong answers, 68% overall). The honest measure is the third set: 58 of 85 (68%), with English strongest (13/15) and Hausa, Yoruba and Igbo at 60 to 70%. Most misses were refusals rather than wrong answers, and the one partisan answer led to a five-language partisan check. To validate in a real setting we would need: the corpus re-checked against current law, many more speakers per language, real-user testing with partners, a security review, and per-reviewer accounts.
