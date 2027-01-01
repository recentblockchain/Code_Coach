# CodeCoach AI V7.1 / V7.2 test report

Date: January 1, 2027. Python 3.12.16, Linux. Base commit ab8ad8c969c188c7fdf55d809fc1f42e052d000f. Original package file-level manifests: all entries verified (V6: 14, V7: 23). Original source, results, and notebooks retained unchanged under v6/ and v7/. The historical repository's V2–V5 sources and docs have not been altered.

## Regression results
| Suite | Passed | Failed |
|---|---:|---:|
| V4 | 26 | 0 |
| V5 | 8 | 0 |
| V5 preserved V4 | 26 | 0 |
| V6 | 14 | 0 |
| V7 | 9 | 0 |
| V7.2 | 7 | 0 |
| V8 API | 2 | 0 |
| Total | 92 | 0 |

The total counts repeated baseline suites and test methods, not unique cases. V5 tests check cached Clang, isolation, Unicode and OOP results; no fresh Clang 17 benchmark or namespace isolation validation was conducted. V3 has no standalone unittest suite. V6/V7 evaluation and V7 ablation were independently rerun. V6/V7 18-row pilot metrics reproduced: V7 strict source flags TP 0, FP 1, FN 6, TN 11; inferred-contract proxy TP 2, FP 1, FN 4, TN 11.

## Notebook execution
Both TCP and IPC kernel startup failed due to environment restrictions. A trusted IPython in-process runner successfully executed all 3 code cells each of V6 and V7, captured real outputs and schema-validated both notebooks. This is real cell execution, but not a successful Jupyter kernel transport session. Original notebooks are preserved. Conventional nbclient runner is provided for a host with permitted kernel sockets.

## External validation
Source: UMass ML4ED ProgFeed Dataset, https://github.com/umass-ml4ed/progFeed-dataset-public, CC BY 4.0; commit e020c7c013187dba7b4130991eadc539d115526a; CSV Git blob daee97263707d449b9f9df63691372efba048b60 verified. Frozen task-disjoint proxy sample: 516 rows (252 failed and 264 passed) across 33 test names; 202 conflicted task/normalized-source groups excluded. Exact normalized AST duplicates excluded and source samples not redistributed. The test labels are independent historical autograder outcomes, not human defect labels. Student overlap, near-duplicates and task-label noise remain possible. No code from the submissions was run.

| Version | TP | FP | TN | FN | Proxy precision | Proxy recall | Proxy F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| V7 | 10 | 0 | 264 | 242 | 100% | 3.97% | 7.63% |
| V7.2 | 10 | 0 | 264 | 242 | 100% | 3.97% | 7.63% |

No abstentions, no new rule records in this holdout. The external results show no gain, and low recall precludes automated grading. The 100% proxy precision is based on only 10 flagged rows; it is not a general accuracy claim.

## Targeted semantic verification
55 developer-generated cases comparing literal index checks with actual trusted Python built-in indexing semantics: 39 IndexError and 16 valid. V7: 0/39 defects detected, 0/16 false positives; V7.2: 39/39 detected, 0/16 false positives. Empty literal pop/remove, bounds, abstention, no-execution and feedback pending are checked in unit tests. This demonstrates new rule coverage only, not independent generalization. Conditions and execution reachability remain unmodeled.

## V8 foundation
TestClient integration confirms instructor-only class creation, scoped enrollment/assignment access, learner submission, static evidence, no automatic grade, instructor-only grade/feedback, cross-class access denial and invalid credential rejection. SQLite, local Basic authentication and resource-bounded worker are not deployment security. No live browser, LLM, C++ runtime, LMS, production deployment, independent human annotation or classroom efficacy trial. See V8 README gates.

## Reproduction and evidence
See v7_1/test_logs, v7_2/holdout_results.json and semantic_oracle_results.json. The recovered package and legacy code remain unchanged; reproduce archival runs from disposable copies. Remaining work: blinded reviewer validation against original verified specifications, improved contract-aware inference, independent new holdout, then secure V8 UI/provider integration and classroom pilot.
