# V7.1 reproducibility checkpoint

V6/V7 directories are byte-for-byte recovered from the saved ZIPs. The original SHA256SUMS manifests pass. New executed notebooks live here, not in the archived directories.

Run `python -m pip install nbformat nbclient ipykernel ipython` in a trusted environment, then `python v7_1/execute_notebooks.py` from the repository root. It runs copies in a temporary directory via a Jupyter IPC kernel. TCP and IPC failed at kernel startup in the validation environment. `python v7_1/execute_cells_fallback.py` instead ran all six trusted code cells sequentially using IPython in-process, with captured genuine outputs. No Jupyter kernel service is claimed. Neither runner executes student code.

To reproduce tests without changing archival result files, copy V6/V7 directories to temporary paths first. See TEST_REPORT.md.
