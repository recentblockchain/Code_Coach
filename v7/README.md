# CodeCoach V7: source-only diagnostic research extension

V7 preserves V6 in `baseline_v6/` and adds coordinated deterministic analysis components. It is not a full replacement for V5, and does not claim independent educational or diagnostic validation.

## Reproduce
Python 3.13.5 used for recorded results; POSIX/Linux required for the resource-limited worker. No external dependencies for the scripts. From this directory:

```sh
python evaluate.py
python compare.py
python -m unittest -v test_v7
```

For the notebook, install `nbformat`, `nbclient`, `ipykernel`, and Jupyter in your own environment. Verify the shipped manifest before regenerating files: `sha256sum -c SHA256SUMS`.

## Architecture
SyntaxAgent parses and checks contextual compilation (creates a code object but never executes it); FlowAgent performs structured termination analysis; RiskAgent performs bounded constants, limited type and nonzero-guard reasoning; LegacyPatternAgent restores selected V5 Python pattern checks; ContractAgent validates a narrowly supported literal stdout contract; EvidenceAgent sorts/deduplicates; FeedbackAgent creates deterministic evidence-linked explanations pending human approval. The orchestrator records the component trace. No LLM is called. `worker.py` uses a fresh process, 2 s CPU, 1 GiB address-space and 5 s caller timeout. These limits are not a security sandbox; no network isolation is enforced. The pilot is analyzed through this worker; the paired ablation uses the same trusted analyzer in-process.

## Results and limitations
18/18 pilot records analyzed; one source defect, two inferred contract mismatches, five conditional-risk records, one conflicting task/source group. Historical verdict agreement remains 13/18 with the inferred contract (same as V6); it is not diagnostic accuracy. The reduction in risk records is not a measured reduction in false positives. V6 baseline is re-evaluated in compare.py; V5 results are preserved historical results, not a rerun. Nine unittest methods passed including 26 targeted subcases in test_examples. These are developer-authored checks, not independent annotations.

The flow algorithm is structured and incomplete, not a full CFG or abstract interpreter. Constant/type reasoning assumes ordinary built-in behavior and does not model dynamic binding, aliasing, arbitrary calls, exceptions, or full path merges. Pattern warnings are heuristic. Contract support remains literal stdout only; input ranges, function semantics, and verified original specifications are outstanding. C++ and full V5 regression parity are not implemented. No full ProgFeed corpus or original failure traces retrieved. No independent reviewers or student experiments. No GitHub writes. No student source executed.

See VALIDATION_PROTOCOL.md for next independent study steps. Annotation template intentionally blank; do not interpret missing annotations as negative labels.

Notebook execution was attempted but the kernel died in the build environment. The distributed notebook is unexecuted and schema-validated. Standalone scripts and tests ran successfully. The worker's initial 256 MiB address-space cap caused intermittent MemoryError; the final 1 GiB cap passed the full pilot. The worker is not a security sandbox.
