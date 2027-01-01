# External validation audit and follow-up protocol

## Case adjudication (single-reviewer, provisional)
| ID | Evidence | Classification | Evidence needed |
|---|---|---|---|
| 01 | Literal greeting differs from accepted 02 in case and punctuation | Inferred contract mismatch | Original expected stdout |
| 03 | Extra leading space plus same differences as 01 | Inferred contract mismatch | Original expected stdout |
| 05 | Prompt suffixes I and 2, typo, repeated string multiplication and output separators | Unresolved task semantics | Prompt, input examples, testcase output |
| 06 | Quotient and remainder; unknown divisor | Conditional risk, failure unresolved | Domain guarantees, expected formatting, failure trace |
| 07 | Same ordinary-list behavior as 11, modulo intermediate variable; missing task may raise | Conditional risk, failure unresolved | Full file, testcase, receiver type, test setup |
| 08 | Identical source and task to accepted 12 | Conflicting observable label | Original submission context and test execution evidence |
| 09 (accepted) | Nested functions after unconditional return (lines 4 and 7) | Source-level unreachable statements, outside tested add_task behavior | Intended module structure |

No original failure cause is independently confirmed; 01/03 match an inferred contract, 06/07/08 exhibit conditional risks not proven failures. 05 has no new flag. V5 static rules focus on selected recursion, indexing and loop patterns; absence of flags is expected for tasks outside coverage. The external dataset unit is a graded function/test record, not a unique independent program or student. Identical-source conflict means one of the two outcomes must be mispredicted by any deterministic binary source+task classifier; not necessarily a bad original grade. Retain both records and mark conflict, do not relabel silently.

## Actual run
18 analyzed, 17 distinct task/source pairs, 10 task names, 1 conflicting pair, 12 passed and 6 failed. V5 recorded proxy TP=0 FP=0 TN=12 FN=6. New source-defect-only proxy TP=0 FP=1 TN=11 FN=6. With inferred contract: TP=2 FP=1 TN=11 FN=4 (proxy recall 33.3%, precision 66.7%, accuracy 72.2%). Apparent FP is actual unreachable source but not necessarily relevant to tested behavior. Eight records have conditional risks, not counted as defect flags. Three records have a supplied inferred contract (2 mismatch, 1 match); 15 have none. 14 regression tests passed. See raw outputs; no new independent samples and no execution of external source. The V5 recorded baseline is not a fresh run.

## Next independent study
1. Retrieve the pinned original CSV and per-submission results using authorized data access. Verify Git blob integrity. Match source/task plus lab, submission, and testcase metadata; keep identifiers only in restricted linkage file. Recover assignment specifications, input domains, expected outputs and original failure traces. Record ambiguity rather than inferring requirements from grades.
2. Define annotation unit as source snapshot + task specification + relevant test evidence. Two independent reviewers blinded to tool output separately label definite source defect, task-contract violation, conditional risk, no observed defect, or insufficient information; record evidence spans and disagreement. Resolve disagreements by third reviewer; report agreement before adjudication. Do not conflate absent evidence with correctness.
3. Freeze rules and contract registry before holdout. Split by student and preferably by task/lab, grouping duplicates and near duplicates; report overlap and excluded cases. Keep the 18 records as development data only. Use a new, independently selected set covering multiple assignments and both pass/fail outcomes; report sampling procedure, coverage and denominator. Do not claim independent observations from repeated attempts.
4. Compare frozen V5, V6 source-only, V5+V6 union, V6 with verified contracts, and a suitable static-analysis baseline under identical inputs. Use independently annotated defect labels for precision/recall/F1, abstention coverage, defect category recall, localization and conditional-risk precision separately. Keep autograder agreement secondary. Report uncertainty clustered by learner/task when sampling allows; no population inference from this pilot.
5. Archive exact source hashes, tool versions, raw per-case output, annotation guidelines, adjudication log, split manifest, and reproducibility scripts. Do not execute or send submissions to providers. Use process isolation for parser resource exhaustion, independently review security before deployment. Evaluate pedagogical feedback and learning outcomes in separate consented study.
