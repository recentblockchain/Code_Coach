# CodeCoach — Multi-Agent Learning Assistant Research Platform

CodeCoach is a research prototype exploring automated, multi-signal feedback for introductory programming education. This repository contains every version of the system with complete code: the research pipelines (TLT V3 and V4) and the interactive student-facing arenas built on top of them.

> Research prototype, **not** a production grading system. Do not represent the experiments as establishing educational effectiveness.

## Repository layout

| Folder | Version | Contents |
|---|---|---|
| [`v3/`](v3/) | TLT Research V3 | Research notebook, legacy (V2) assistant baseline, results, and **CodeCoach Arena** (`codecoach_arena.html`) — the first interactive student app |
| [`v4/`](v4/) | TLT Research V4 | Modular, reproducible research package (frozen analyzer, benchmark, disjoint label validation, evaluation) and **CodeCoach Arena V4** (`student_test_lab.html`) — the in-browser student test lab |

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
