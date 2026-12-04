# TLT Multi-Agent Learning Assistant V3

Start with `TLT_Research_V3.ipynb`. Keep `legacy_assistant.py` in the same folder. The notebook contains the full new implementation, task catalog, source generation, trusted compiler harness, six-way evaluation, regression tests, optional live-provider adapter, and research protocols.

## Run
1. Install Python 3.10+ and g++ or clang++ (C++17 support), available on PATH.
2. `python -m pip install -r requirements.txt`
3. `jupyter notebook TLT_Research_V3.ipynb` and Run All, or `python execute_cells.py` to execute each Python code cell sequentially and save text outputs.

The delivered notebook's cells were executed sequentially in a Python process after an initial kernel execution was interrupted during repeated C++ builds. The optimized harness completed all cells. The chart is in `research_results/diagnostic_comparison.png`. The text outputs embedded in the notebook are from that actual execution, not a simulated Jupyter run. Re-running will overwrite the output folder and change timing measurements.

## Actual results
20 tasks, 400 variants, 4,800 scheduled cases; 4,320 executed and 480 skipped due to intentionally invalid syntax. 480/480 correct-reference cases passed. 20/20 regression tests passed. Two C++ compiler invocations: one grouped valid unit and one grouped invalid syntax unit with diagnostic filenames. No external provider requests, human participants, GitHub updates or artifact DOI registration.

## Design limitations
Static rules are tuned to the known mutation templates, so perfect development-set scores are not evidence of generalization. Ten semantic mutants survive the selected functional cases; this may reflect equivalent behavior on the bounded input domain. The notebook does not evaluate naturally occurring student mistakes, overflow or general recursion depth. C++ regex rules are not a full parser. The trusted fixture runner is not a sandbox and must not accept arbitrary source. Human approval is a local helper without production authentication or persistence. Live provider adapter is opt-in and untested against real APIs. No live LLM quality or student learning claims are supported.

## Files
- `TLT_Research_V3.ipynb`: full code and research explanation
- `legacy_assistant.py`: unchanged V2 baseline
- `execute_cells.py`: sequential execution utility
- `requirements.txt`: Python dependencies
- `research_results/manifest.json`: 400 source records with SHA-256
- `research_results/functional_results.csv` / `.json`: per-case expected, observed, status and input
- `research_results/compiler_results.json`: actual compiler diagnostics
- `research_results/program_results.csv`: program-level labels, diagnostics and flags
- `research_results/metrics.csv`: confusion counts and metrics
- `research_results/paired_comparison.json`: exploratory paired analysis
- `research_results/regression_tests.txt`: actual test log
- `research_results/summary.json`: environment and experimental summary
- `research_results/diagnostic_comparison.png`: chart
