# CodeCoach — Multi-Agent Learning Assistant Research Platform

CodeCoach is a research prototype exploring automated, multi-signal feedback for introductory programming education. This repository contains every version of the system with complete code: the research pipelines (TLT V3 and V4) and the interactive student-facing arenas built on top of them.

> Research prototype, **not** a production grading system. Do not represent the experiments as establishing educational effectiveness.

## Repository layout

| Folder | Version | Contents |
|---|---|---|
| [`v3/`](v3/) | TLT Research V3 | Research notebook, legacy (V2) assistant baseline, results, and **CodeCoach Arena** (`codecoach_arena.html`) — the first interactive student app |
| [`v4/`](v4/) | TLT Research V4 | Modular, reproducible research package (frozen analyzer, benchmark, disjoint label validation, evaluation) and **CodeCoach Arena V4** (`student_test_lab.html`) — the in-browser student test lab |
| [`v5/`](v5/) | TLT Research V5 | Additive extension: Clang 17 compiler-grade AST diagnostic agent for curated fixtures, external-data pilot (ProgFeed, CC BY 4.0), OS isolation checks, Unicode/object-lifecycle tests, opt-in live provider CLI; preserves V4 in `v5/v4_baseline/` |
App	Public link |Landing page (links to everything)	| https://recentblockchain.github.io/Code_Coach/
CodeCoach Arena  | V4 (student lab) |	https://recentblockchain.github.io/Code_Coach/student_test_lab.html
↳ direct mode | links |	…/student_test_lab.html#challenge · #hunt · #research
CodeCoach Code | Clinic |	https://recentblockchain.github.io/Code_Coach/code_clinic.html
CodeCoach Arena | V3 | (original)	https://recentblockchain.github.io/Code_Coach/codecoach_arena.html
Code_Coach_v5 | run report |	https://recentblockchain.github.io/Code_Coach/Code_Coach_v5.html

The legacy V2 assistant is preserved inside both packages as `legacy_assistant.py` and serves as the comparison baseline.

## V4 research package (`v4/`)

- 30 task contracts × 2 languages × 5 variants = 300 programs; 9,000 scored executions; 18,720 disjoint witness cases
- Six comparison configurations: legacy, generalized static, syntax/compile, scored functional, syntax+functional, hybrid
- Analyzer frozen by SHA-256 (`aca41c39…`) before the recorded run; 26 regression tests
- Headline result (task-held-out split): `compile_functional` and `hybrid` reach precision 1.00 / recall 1.00; the legacy baseline catches 17% of defects

Reproduce:

```bash
cd v4
python -m pip install -r requirements.txt
python run_all.py          # full offline rebuild (needs Python 3.10+ and g++ with C++17)
python -m unittest -v test_v4
```

Cached artifacts from the recorded run are in `v4/results/`.

## V5 research extension (`v5/`)

Additive to V4, not a replacement — the complete V4 code and recorded results are preserved inside `v5/v4_baseline/`. Highlights (see `v5/README.md` for full details and limitations):

- Clang 17 AST + path-sensitive diagnostics on 12 curated C++ fixtures (6 defective flagged, 6 controls clean)
- Source-only external-data pilot on 18 externally authored graded Python snippets (ProgFeed dataset, CC BY 4.0) — never executed, never sent to a provider
- Namespace/resource-limit isolation checks (6/7 passed), Unicode code-point tests, object-lifecycle smoke tests
- Executable opt-in live provider CLI (`live_experiment.py`); 36 schema-valid mocked responses, 0 live requests
- 8 V5 + 26 preserved V4 regression tests passing

Reproduce (Linux with Python 3, Clang/Clang++ 17, `unshare`, `prlimit`):

```bash
cd v5
python rebuild.py
python -m unittest -v test_v5
```

## CodeCoach Arena V4 — student test lab (`v4/student_test_lab.html`)

A single-file interactive app where students test themselves against the *actual* research pipeline, entirely in the browser:

- The real frozen V4 analyzer rules and the exact 30 scored research cases per task (same seeds), executed via Pyodide (Python-in-WebAssembly) inside a Web Worker with a runaway-code watchdog
- **⚔️ Challenge** — solve any of the 30 catalog tasks, watch the five-stage pipeline, get research labels (`all_scored_pass` / `confirmed_defective` with a witness / `syntax_invalid`) and a six-detector dashboard
- **🕵️ Mutant Hunt** — spot the real benchmark mutant in a side-by-side duel; the arena executes both programs and reveals the witness input
- **🔬 Research** — the study's held-out recall results, rendered live
- XP, badges, streaks; progress persisted in `localStorage`; deep links per mode (`#challenge`, `#hunt`, `#research`)

Serve and open:

```bash
cd v4
python -m http.server 8173
# then visit http://localhost:8173/student_test_lab.html
```

(The first load fetches the Pyodide runtime from a CDN, so an internet connection is needed once.)

## Safety stance

Student-submitted Python runs only inside the browser's WebAssembly sandbox; untrusted C++ is never compiled or executed — it receives conservative static lexical review only, matching the research system's policy. The research harness compiles and executes **generated fixtures only**.

## Versions at a glance

| Version | Role |
|---|---|
| V2 (`legacy_assistant.py`) | Original local diagnostic orchestrator; preserved baseline |
| V3 | First complete research benchmark + original CodeCoach Arena |
| V4 | Validated-label benchmark, frozen analyzer, six-detector comparison + CodeCoach Arena V4 student lab |
| V5 | Clang compiler-grade agent, external-data pilot, isolation checks, live-provider CLI (additive; V4 preserved as baseline) |

## Additive V6–V8 development checkpoints (2027-01-01)

- [V6](v6/) and [V7](v7/): original recovered research packages.
- [V7.1](v7_1/): archived-baseline regression logs and notebooks executed via IPython fallback.
- [V7.2](v7_2/): additional literal precondition diagnostics and task-disjoint external proxy test.
- [V8](v8/): local classroom workflow API foundation (not a production release).
- [Test report](v7_1/TEST_REPORT.md): results, limitations and deployment gates.

Existing V2–V5 and published arena files are unchanged. No student submissions were executed in the new analysis. Independent human annotation is still needed; the external proxy recall has not improved.

## V8.1–V8.5 integrated classroom pilot

See [v8_5](v8_5/) for the additive, privately hosted classroom UI / Worker implementation, build instructions, [complete test report](v8_5/TEST_REPORT.md), external and reference validation, and regression logs. The private deployment is an owner-only synthetic pilot, not an institutional deployment. Optional model calls require an authorized model and server-side secret; the shipped private build currently uses labeled deterministic hints. Previous version directories and Pages application files remain untouched.

## V8.6 agent reliability and independent reference checks

See [implementation and activation gates](v8_6/README.md) and [test report](v8_6/TEST_REPORT.md). Prior versions remain frozen.

## V8.7 — six programming-language tabs

[Source and instructions](v8_7/README.md) · [Test report](v8_7/LANGUAGE_TABS_REPORT.md)

## V8.8 — language curriculum

[15 language sections and three levels](v8_8/README.md) · [Curriculum and validation report](v8_8/CURRICULUM_REPORT.md)

## V8.9 — separate course syllabi

[14 standalone syllabi](v8_9/syllabi/) · [Implementation](v8_9/README.md) · [Test report](v8_9/SYLLABUS_REPORT.md)
