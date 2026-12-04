# Multi-Agent Learning Assistant V4 — reproducible research package

This is a local, modular successor to V3. GitHub has not been changed. The system is a research prototype, not a production grading system.

## Run

Use Python 3.10+ and GCC with C++17 support (the supplied experiment records the actual versions in `results/environment.json`). From the extracted `tlt_v4` directory:

```
python -m pip install -r requirements.txt
jupyter notebook TLT_Research_V4.ipynb
```

The notebook opens with cached, actual experimental artifacts; switch `REBUILD` to `True` to rerun the full benchmark and disjoint label validation. Alternatively use `python run_all.py`. The offline experiment makes no provider API requests. `python -m unittest -v test_v4` runs the regression suite.

## Research design

- 30 task contracts, 18 development tasks, 6 validation tasks, 6 task-held-out tasks; two languages; five variants per task/language: reference, internal algorithm mutation, boundary mutation, neutral no-op mutation, syntax mutation. This yields 300 programs rather than the aspirational 600. The purpose is to improve label validity, not merely enlarge the sample.
- 30 scored inputs per variant (16 common, 4 paradigm-specific and 10 task-seeded random). The bounded integer-vector domain avoids uncontrolled overflow in the selected cases. String tasks map vectors to a three-character alphabet; object tasks test a single constructed object, not a full class lifecycle.
- Initial 156 small-domain inputs support reference checks and reversal relations. A separate 156-input witness pass per internal/boundary mutant excludes every scored input and confirms its behavioral label. A neutral mutation is equivalent by construction, not inferred from passing tests. Unresolved mutants are excluded from binary metrics. Syntax-invalid labels come from compilation checks; compiler detection of those labels is definitional.
- The same `analyzer.review` is used by research and student review. The analyzer is frozen by SHA-256 before the recorded full run. Python rules use AST structure; C++ uses conservative lexical patterns and the legacy robot rule. Task contracts are recorded but are not automatically interpreted as formal semantic specifications. Held-out tasks and a length-alias boundary expression were not used for rule matching; nevertheless all data and rules were authored within the same project, so this is not blind external validation or a fully disjoint mutation-family test.
- Generated sources only: C++ valid functions compiled together for efficiency, invalid variants checked individually; each executable program variant gets its own subprocess and wall-clock timeout. Python fixtures use isolated interpreter mode `-I`. These controls are not an OS sandbox. Resource-limit enforcement was attempted but did not work reliably in the execution environment and was omitted. Do not compile or execute arbitrary submissions. Student review only parses text/lexical structure.
- Six comparison configurations: legacy, generalized static, syntax/compile, scored functional, syntax+functional, hybrid. The program is the evaluation unit. The task-cluster bootstrap estimates descriptive uncertainty for this suite, not an inference to real student populations. Metamorphic reversal and concatenation checks provide additional diagnostic observations, not a claim of exhaustive correctness.
- Three provider protocols/adapters and three evidence arms. Only mock calls are performed. The mock intentionally abstains from defect classification, so no model accuracy, hallucination rate or pedagogical effectiveness is estimated. The live path requires explicit opt-in, credentials and researcher-selected model IDs. Provider response schema validation checks structure and line ranges, not truth. Cost estimates require researcher-supplied token rates. API compatibility must be verified before using live adapters.
- The local SQLite approval demonstration uses PBKDF2 credential verification, a reviewer role, and a persisted decision bound to source/report hashes. It is not production authentication, a tamper-proof audit trail or proof of human review. The rubric CSV is a proposed protocol, not collected participant data.

## Modules

| File | Role |
|---|---|
| catalog.py | Task contracts, independent oracles and partition |
| analyzer.py | Source-only diagnostic rules and unified review |
| legacy_assistant.py | Preserved V2 baseline |
| benchmark.py | Trusted source generation, scored tests and preliminary labels |
| label_validation.py | Separate disjoint counterexample pass and final classification |
| evaluation.py | Cluster bootstrap, mock provider experiments, CSV export and integrity checks |
| feedback.py | Structured advisory feedback, optional live adapters |
| oversight.py | Local reviewer-role/audit prototype |
| test_v4.py | Automated regression tests |
| run_all.py | Offline rebuild orchestration |

## Limits before publication

The sample is synthetic, not independently expert-annotated student code; only five variants per task/language; lexical C++ analysis is not compiler-grade source parsing; some legitimate student forms are missed; no independently collected blind test set, real LLM outputs, independent instructor scoring or student learning outcomes. A general-purpose sandbox, hardened authorization and archival DOI are outside this local prototype. Do not represent the experiment as establishing educational effectiveness.
