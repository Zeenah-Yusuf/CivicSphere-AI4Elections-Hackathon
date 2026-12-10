# Model / System Card: CivicSphere NG

## Summary

CivicSphere NG is a system of small, inspectable components, not one large model. Version 1.0 (prototype), December 2026. Authors: team Nexus SafeSphere (see README).

| Component | Model type |
|---|---|
| Voter Assistant | Retrieval with BAAI/bge-m3 sentence embeddings, cosine similarity, threshold 0.70, margin 0.03, decoys |
| Voice | YarnGPT hosted speech-to-text (model reported by the API as `nti-asr-stream-600m-v1-0`), with NaijaVox-2.0 (CTranslate2 int8) on our own server as automatic fallback, plus term correction |
| Claim Desk | Text similarity to reviewed claims (threshold 0.80) plus a priority heuristic |
| Result Checker | Five rules plus an Isolation Forest watchlist |
| Report triage | TF-IDF and logistic regression, calibrated |
| Accessibility advisories | Weighted rules |

Earlier per-module cards by Innocent Ojisua are kept in `docs/project/legacy_model_cards/` for history. This card replaces them where they differ.

## Intended use

- **Users:** voters (especially speakers of Hausa, Yoruba, Igbo and Pidgin, older people, people with disabilities), citizens reporting problems, and trained reviewers.
- **Tasks:** answer common voter questions from approved text; guide people to the right screen; take anonymous reports; prioritise rumours, reports and result sheets for human review.

**Out of scope:** declaring results; deciding eligibility; judging whether a claim is true; accusing anyone of fraud; persuading or targeting voters; profiling individuals; sending reports to police or security agencies; any use on live electoral systems.

## Training and data

- Voter Assistant: no training. It indexes the approved answer corpus written by the team from public INEC documents, plus paraphrases and decoys. Languages: en, pcm, ha, yo, ig.
- Claim Desk, Result Checker, triage and advisories: organiser synthetic pack only (100% synthetic).
- Voice: no training by us. Evaluated on 40 clips recorded by team members.
- Known gaps: answers cite the 2023 INEC procedures and must be re-checked against the 2026 Electoral Act and 2027 guidelines; dialect coverage within each language is untested.

See `DATASHEET.md`.

## Evaluation

| Slice | n | Result | Notes |
|---|---|---|---|
| Voter Assistant, development set (en, pcm) | 18 | 18 correct, 0 wrong | Thresholds tuned on this set |
| Voter Assistant, test set (en, pcm) | 17 | 17 correct, 0 wrong | Also used for the threshold sweep |
| Voter Assistant, third set (ha, yo, ig, en, pcm) | 85 | 58/85 correct (en 13/15, pcm 6/10, ha 12/20, yo 14/20, ig 13/20); 9 wrong answers; 18 false refusals | Independent reviewers' questions, scored once |
| Voice end-to-end, all 5 languages | 8 | 8 correct answers | Live API, YarnGPT |
| Voice fallback (NaijaVox on our server) | 7 | 5 correct, 2 safe refusals, 0 wrong | 11 to 16 s per clip |
| Voice transcription | 40 | Word error rate 18.4% (en 10.0%, pcm 9.0%, ha 30.0%, yo 12.5%, ig 31.6%); spoken question to correct answer 37/40, 3 refusals, 0 wrong | Median 2.3 s per clip; Hausa and Igbo have the most errors |
| Claim Desk, unseen templates | 91 test claims (300 claims, 21 templates, split by template) | 0.46 accuracy at full coverage; 1.00 accuracy on about 32% of claims at threshold 0.80 | Small sample, wide uncertainty |
| Result Checker rules | 42 anomalies | precision 1.00, recall 1.00 | Rules written knowing the injected types |
| Result Checker watchlist | 180 results, 10 anomalies | precision 0.20, recall 0.80, F1 0.31 | Low priority only |
| Report triage | 400 reports, 5-fold cross-validation | accuracy 0.56; recall 0.83 on severity 3 to 4 | At the ceiling of the labels |

Test set construction and leakage checks are in `EVALUATION_REPORT.md`. Baselines: TF-IDF retrieval (earlier prototype) for the Voter Assistant; category majority for triage.

## Error analysis

| Failure | Example | Consequence | Who bears it |
|---|---|---|---|
| Wrong answer from retrieval | A paraphrase matching a near topic | A voter acts on the wrong guidance | The voter. Mitigated by abstention, citations and decoys |
| False refusal | A valid question phrased unusually | The voter is pointed to INEC instead | The voter (inconvenience) |
| Mis-transcription | "BVAS" heard as "beavers"; Igbo "vootu" as "vot" | Wrong or no answer | The voter. Mitigated by term correction and confirmation in ha, yo, ig |
| Short audio rejected | A 1.8 s Pidgin clip | Voice fails | Fixed by padding to 2.5 s |
| Rumour similarity misleads | A new false claim near an old true one | A reviewer is primed wrongly | The reviewer. The app never shows a verdict |
| False positive result flag | A legitimate round number | A reviewer spends time | The reviewer; benign explanations shown |
| Missed severe report | A severe report triaged low | Slower attention | The reporter and the affected voters |

## Fairness and bias

- Tested in five languages. Hausa and Igbo transcripts lose some characters and merge words more than English and Yoruba, so we confirm transcripts in Hausa, Yoruba and Igbo.
- Recorded clips came from a few speakers; accents, ages and noisy environments are under-represented.
- Pidgin has no standard spelling, so paraphrase coverage matters more.
- Third set: English 13/15, Pidgin 6/10, Hausa 12/20, Yoruba 14/20, Igbo 13/20. The Nigerian languages do worse than English, mostly through refusals between two similar polling-unit answers; this is the main fairness gap to close.

## Uncertainty and abstention

- Voter Assistant: abstains below similarity 0.70, below margin 0.03, on a decoy match, on injection attempts and on empty input. The refusal says why in plain words and points to INEC.
- Claim Desk: shows similar claims only above 0.80; otherwise "no similar reviewed claim".
- Result Checker: rule flags are high priority; statistical flags are low priority and labelled as a watchlist.

<!-- update 9 Dec 2026: before Human oversight -->
### Rules that are not models

- Page suggestions (`next_page`) are fixed keyword rules in five languages, not a trained model. They only suggest a screen.
- Photos are not analysed by any model; they are only cleaned of metadata, resized and shown to human reviewers.

## Human oversight

Reviewers decide every rumour, report and result flag in one queue, with a note. Reporters see the status and the reviewer's note. Every decision is written to the hash-chained evidence log, and `/v1/verify-chain` shows whether it is intact.

## Ethical and legal considerations

- Nonpartisan: no candidates, parties or persuasion; output guardrails block partisan wording.
- Data protection: designed with the Nigeria Data Protection Act 2023 in mind: no identity collected from reporters, minimal data, deletion by the reporter, small-count suppression. Voice goes to a third party, disclosed on screen. Legal and policy review against the Electoral Act 2026 and the Nigeria Data Protection Act 2023 by Precious Kulutuye, the team's research and policy lead. A further review by the organisers' or a partner's legal advisers is needed before any real use.
- Electoral law: answers cite INEC sources; the system never states rules it cannot cite.
- Misuse risks: flooding the rumour or report queues; fake reports targeting a unit. Mitigated by rate limits and human review; not solved.

## Maintenance

- Owner: lead engineer, team Nexus SafeSphere. Issues: GitHub issues on this repository.
- Updates: new or changed INEC guidance needs corpus edits, re-embedding (`python -m scripts.embed_all`) and a re-run of all question sets.
- Monitoring: uptime check every 4 minutes; refusal and wrong-answer rates should be reviewed weekly if piloted.
