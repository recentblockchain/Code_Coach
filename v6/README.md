# CodeCoach V6 external validation extension

This is a standalone additive Python external-validation module, not a full replacement of CodeCoach V5. No remote repository writes were performed. V5 analyzer execution, C++ experiments, and live providers were not rerun. Use alongside V5, not in place of its original analyzer. The original pilot and recorded baseline results are byte-identical to their Git blobs (verified locally). No student code was imported, compiled to bytecode, or executed; only AST parsing and inspection were performed. AST parsing is not a certified sandbox: size/node bounds are partial mitigations; use an isolated resource-limited worker for arbitrary hostile inputs.

## Reproduce
Python 3.13.5 used; core scripts require only standard library. From this directory:

```sh
python make_pilot.py
python evaluate.py
python -m unittest -v test_v6
```

For the optional notebook install Jupyter, nbformat, nbclient and ipykernel in a trusted environment, then open `CodeCoach_V6.ipynb`. The notebook regenerates results using local trusted analysis code. No external network calls. The shipped notebook contains executed outputs. `results/records.csv` and JSON contain line-level findings and SHA-256 hashes; `results/summary.json` contains aggregates. `test.log` records actual tests. `SHA256SUMS` checks shipped files (regenerated files may differ across Python versions; test timing varies).

## Provenance and attribution
- CodeCoach V5: https://github.com/recentblockchain/Code_Coach/tree/main/v5
- Input: https://github.com/recentblockchain/Code_Coach/blob/main/v5/external_pilot.jsonl (Git blob 21e328166b3b9d3414d4924f6e729a99bb294bc7).
- Baseline: https://github.com/recentblockchain/Code_Coach/blob/main/v5/results/external_pilot.json (Git blob 8bb6396d0c66d2163e3859781657237680d4e942). V5 recorded flags are joined by ID, task, verdict and source hash, not recomputed.
- Original data: UMass ML4ED ProgFeed Dataset, https://github.com/umass-ml4ed/progFeed-dataset-public ; data dictionary https://github.com/umass-ml4ed/progFeed-dataset-public/blob/main/DATA_DICTIONARY.md . V5 attributes the source CSV (blob daee97263707d449b9f9df63691372efba048b60) to CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). V6 retains V5's redacted transcription unchanged; adds findings and inferred contract. Original CSV and full per-submission results not independently retrieved in this run; verify original license and full provenance before wider distribution. No identifiers beyond existing pilot IDs included.

## Findings and evaluation interpretation
See REVIEW.md. The new rules were developed after inspection of the same pilot: this is a retrospective development-set experiment, not independent external accuracy validation. Proxy confusion matrices compare flags with test outcomes, not semantic defect labels. Source defects, inferred contract mismatches and conditional risks must remain separate. The source-only analyzer lacks type inference, alias analysis, complete control flow, interprocedural reasoning, and V5 legacy rules; it is an additive module, not a superset. A zero flag is not proof of correctness. Literal output comparison assumes the standard builtin print and default runtime behavior. Collection and division warnings can be benign, including in accepted prime tests; no path feasibility is asserted. Unreachable code may be outside the graded function. Do not claim improvement in general defect recall or learning outcomes.
