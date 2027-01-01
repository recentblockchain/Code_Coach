# CodeCoach V8.1–V8.5 implementation and verification report
January 1, 2027 | Python 3.12.16, Node 24.24.0, g++ C++17 reference; baseline GitHub commit 98a6e3449fac0b838eb01c283abd3d6f09e88d6a.

## Milestones and status
- V8.1: responsive instructor and learner dashboards, D1 class/enrollment/assignment/submission/review persistence, repeated submissions and visible instructor grades; hosted synthetic role workflow verified.
- V8.2: real external HTTP model adapter for three sequential roles (diagnosis, Socratic generation, verifier), consent, cap, timeouts, fallback. Mock adapter tests passed. No live key configured, zero live model requests; live availability and pedagogical quality unresolved.
- V8.3: six editable labs (3 Python, 3 C++), exact stdout contract, trace, step navigation, conditional advisory findings, unsupported-source abstention. Restricted straight-line interpreter; no arbitrary source execution or full language compiler.
- V8.4: progress analytics, scoped Excel/PDF exports, FAQ and About. Report data includes authorized latest 1,000 submissions, grade and feedback, not raw code. PDF ASCII limitation.
- V8.5: ChatGPT authentication on owner-private deployment, server-side authorization, same-origin mutation checks, parameterized SQL, evidence-linked advisory, no automatic grading. Owner bootstrap assumes confirmed owner-only audience. Private D1-backed deployment succeeded and was accessed as owner. Independent separate student login, performance and security audit, institutional data handling and backup/retention not verified. Synthetic QA class persists for review.

## Regression methods
| Suite | Passed | Failed |
|---|---:|---:|
| V4 |26|0|
| V5 |8|0|
| V5 preserved V4 |26|0|
| V6 |14|0|
| V7 |9|0|
| V7.2 |7|0|
| V8 previous API |2|0|
| V8.5 new Node tests |8|0|
| Total |100|0|

The baseline suite was rerun in disposable copies to preserve checksums. V5 includes cached checks; not a new Clang or isolation run. Eight new Node test methods cover six labs, contracts and abstention, signed integer division, auth and CSRF, cross-role/cross-class access, enrollment and grading, mocked three-stage AI, no-consent/no-key and verifier rejection, and report format. XLSX opened in openpyxl with score and feedback; PDF parsed with pdfinfo and pdftotext. Reports generated from synthetic data.

## Hosted browser verification
- Dashboard loaded as instructor; created synthetic QA class and Python assignment.
- Owner-only synthetic learner switched, joined by class code, opened assignment, analyzed code; output 4 and contract matched; requested and received labeled deterministic hint.
- Submitted code; instructor saw pending submission, recorded synthetic score 100 and feedback; learner dashboard showed reviewed grade.
- C++ practice output 42, matched contract, trace advanced from a=6 to a=6,b=7.
- Learner and instructor each successfully triggered both XLSX and PDF browser download events; local export content parsed separately.
- FAQ, About and dashboard navigation loaded. No separate authorized real learner account, bulk/concurrent users, real LLM, accessibility audit or mobile browser check. Private synthetic test class intentionally retained.

## External and reference validation
UMass ML4ED ProgFeed dataset (CC BY 4.0), https://github.com/umass-ml4ed/progFeed-dataset-public, commit e020c7c013187dba7b4130991eadc539d115526a, CSV blob daee97263707d449b9f9df63691372efba048b60. Original test_hello in autograders/lab00_autograder/test.py checks Hello, World! after removing one trailing newline. The new restricted interpreter predicts the corresponding fixed output. Rule and extraction script hashes were frozen before the run. 26 distinct normalized ASTs after excluding the V6 pilot shapes and conflict groups; all 26 historically failed, same task as a prior pilot (not task-disjoint). Detected 22, abstained 4 (84.6% coverage of failures counting abstentions as undetected). No accepted controls, so precision/specificity/generalization are not estimable. Historical status is proxy, no independent human annotation. Student code was never executed or redistributed. See external-validation.json.

80 trusted, developer-generated arithmetic cases compared to independent reference CPython and g++17 output: Python 40/40, C++ 40/40. This is targeted semantic verification only. See reference-oracle.json. V7.2's earlier 516 external task-disjoint sample remains recorded and unchanged, with 3.97% proxy recall. These datasets cannot be pooled as a general accuracy result.

## Deployment and limitations
Private hosting publication succeeded and the actual D1 workflows were exercised in browser. Owner can switch synthetic demo roles; this is not the same as testing two independent live identities. The previous public Pages site is unchanged. The model adapter will not make live calls without a server-side authorized model/key and consent. No student accounts or actual educational records were imported. Model outputs cannot be guaranteed and are not grading evidence. PDF ASCII substitution and export row limit are disclosed. Next: authorize private model configuration, live synthetic model testing, independent task/defect annotation, broader contracts, institutional identity/privacy/accessibility/load/security review, approved classroom pilot.
