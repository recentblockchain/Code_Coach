# CodeCoach AI V8.6 test report
January 1, 2027. Base GitHub revision: 88e5a7c2f2679558c836d5de41c22a46b87fbf13. This is an additive revision; V2–V8.5 remain unchanged.

## Release scope
- Three sequential OpenRouter roles (diagnosis, Socratic question, verifier). Each reports status without returning secrets, raw provider errors, or diagnosis text. HTTP errors, malformed/truncated/refusal responses, verifier rejection, timeout and no-consent conditions fall back to the deterministic tutor. Provider data collection is denied in routing settings; this does not establish institutional privacy compliance. Full-line source comments are omitted from external requests; inline comments and code may still contain sensitive information. Synthetic code only.
- No arbitrary student code execution or autonomous grading. Added bounded, optional input fixtures in the simulator for external benchmark evaluation only; ordinary classroom tasks still have no input fixture support in their UI. Reserved Python keywords abstain. Existing owner-only access and persistent classroom schema unchanged.
- OpenRouter production runtime configuration was inspected and the two required settings were absent. No access to the key previously stored in a different application. No live requests attempted; real diagnosis, Socratic quality, verifier quality, actual provider routing and quota remain **unverified**.

## Regression methods run
| Suite | Passed | Failed |
|---|---:|---:|
| V4 | 26 | 0 |
| V5 | 8 | 0 |
| V5 preserved V4 | 26 | 0 |
| V6 | 14 | 0 |
| V7 | 9 | 0 |
| V7.2 | 7 | 0 |
| V8 | 2 | 0 |
| V8.6 Node | 20 | 0 |
| Total | 112 | 0 |

Historical suites rerun in disposable copies. V5 may use cached compiler checks. New tests include role and consent enforcement, end-to-end instructor and synthetic learner workflows, report formats, stage sequencing, data-collection routing, no-key fallback, HTTP 401/402/429, error within HTTP 200, truncation, refusal, malformed JSON, timeout, local rejection of a model-approved direct solution, bounded input fixture and keyword rejection. Mock tests use fabricated responses, not actual LLM responses. See regression logs. Build and syntax checks are additional checks, not counted as test methods.

## Independent reference checks and external proxy benchmark
Trusted generated fixtures: 40 Python outputs matched CPython, 40 C++ outputs matched g++17. Only trusted generated code executed. This is independently implemented runtime validation, not independent human defect annotation.

Externally authored ProgFeed dataset (CC BY 4.0), https://github.com/umass-ml4ed/progFeed-dataset-public, revision e020c7c013187dba7b4130991eadc539d115526a; CSV blob daee97263707d449b9f9df63691372efba048b60. Test: pre-lab01 ab.py concatenates two ten-letter inputs; original autograder strips input prompts through AST rewriting. Select unique consented AST shapes excluding pilot shapes and the 516 selected V7.2 holdout shapes; exclude conflicting historic verdicts. Initial extraction used the wrong lab spelling and yielded zero rows; corrected to pre-lab01 before evaluating. Freeze hashes recorded. 3 fixed string pairs, not original 50 random trials or author metadata tests; original verdicts are proxy labels. No source execution, no model calls, no student code republished.

| Historical verdict | Flagged | Clear | Abstained | Total |
|---|---:|---:|---:|---:|
| Failed | 2 | 0 | 9 | 11 |
| Passed | 4 | 15 | 2 | 21 |
| Total | 6 | 15 | 11 | 32 |

Proxy flag precision 2/6 = 33.3%; failure detection inclusive of abstentions 2/11 = 18.2%; 21/32 = 65.6% non-abstained coverage. These are not ground-truth defect precision/recall. Four positive predictions on historical accepted submissions and nine failed abstentions are consequential limits. Do not use for grades. No independent human annotations or live model-quality results. Do not pool with previous same-task hello benchmark or V7.2 proxy study.

## Secure activation and gates
1. In CodeCoach's server-side production secret settings, configure OPEN_MODEL_API_KEY with an existing authorized key and OPEN_MODEL_ID with an OpenRouter model slug. Never paste the key into chat, source, browser JS, commits, reports or log output. A secret in another project cannot be read from its redacted configuration.
2. Redeploy with the production settings; sign in as owner; use a synthetic lab and opt in. For a successful hint, all three states must be responded/responded/accepted, three actual provider calls, and output passes deterministic policy.
3. Repeat on Python and C++ including defect, correct, unsupported, and prompt-injection cases; have an independent instructor review blinded hints and source-level labels. Check provider-side quota and consent controls. Keep classroom deployment closed until institutional security/privacy, real learner login, accessibility and load testing.
4. Model verifier is not an independent human evaluator; using a shared model does not imply statistically independent judgments. No claim of production readiness.

Official OpenRouter docs consulted: https://openrouter.ai/docs/api-reference/authentication ; https://openrouter.ai/docs/api-reference/errors-and-debugging .
