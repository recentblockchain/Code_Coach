# V7.2 additive static diagnosis and external validation

New literal list/tuple/string/bytes indexing and empty list pop/remove precondition checks augment V7. Results describe defects *if reached*, not runtime reachability or grading outcomes. No arbitrary user code runs. Python only; C++ remains the legacy conservative static analyzer.

## Reproduce

- `cd v7_2 && sha256sum -c FROZEN_SHA256SUMS && python -m unittest -v test_v72 && python semantic_oracle.py`
- Retrieve the ProgFeed dataset from https://github.com/umass-ml4ed/progFeed-dataset-public at commit e020c7c013187dba7b4130991eadc539d115526a (CC BY 4.0, original dataset authors). Run `python v7_2/holdout.py /path/to/all_submissions_consolidated.csv` from the repository root. The script checks the CSV Git blob and writes only aggregate results.
- The holdout excludes the ten pilot test names and exact normalized source duplicates, excludes conflicting labels within task/source groups, removes common metadata checks, and caps at eight rows per task/status. Selection is deterministic and the rule/selection files were hashed before the first holdout run.
- Historical pass/fail is an external task-level proxy, not independent defect annotation. Students may overlap the pilot; near-duplicate semantic filtering and a reviewer-blinded annotation study remain outstanding. No fresh student data or identifiers are distributed. No claim of educational effectiveness.
- The 55 generated semantic cases use actual trusted Python built-in operations as an oracle, not external student code. They are deliberately targeted to the new rule and not independent holdout evidence.
