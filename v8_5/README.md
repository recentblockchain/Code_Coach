# CodeCoach AI V8.1–V8.5 integrated classroom pilot

This additive version delivers a private Site-compatible Cloudflare Worker ESM application with D1 persistence, instructor and learner interfaces, editable Python/C++ practice, source-contract simulation, visual debugging trace, optional real OpenRouter-compatible model pipeline, analytics and genuine XLSX/PDF exports. V2–V8 original directories are unchanged. V8.1–V8.5 are feature milestones implemented as one integration checkpoint.

## Build and test
Node 24+ (node:sqlite for local tests), Python 3 and g++ for trusted reference checks:
```sh
cd v8_5
node scripts/build.mjs
npm test
python scripts/reference-oracle.py
python scripts/external-validation.py /path/to/ProgFeed/all_submissions_consolidated.csv
```
The build emits dist/server/index.js (single ESM Worker), and creates src/ui.mjs from the three UI assets. The latter is generated, not checked in. The D1 migration is in drizzle/. On Sites, configure an owner-private audience and a .openai/hosting.json file with the registered project_id, d1:"DB", r2:null; use the supported source sync/build/publish workflow. Do not widen the audience before the owner is initialized and institutional approval is obtained.

## Usage
The platform's authenticated identity header is used by the private hosted Worker; no application passwords are created. The sole private owner becomes instructor upon first access. For synthetic testing, select Try learner demo, enter the instructor's class code and a synthetic alias. Instructor creates exercises with an exact stdout contract, learner submits evidence, instructor manually enters scores and feedback. No arbitrary submitted code is run; the interpreter deliberately supports a limited straight-line subset, not full Python or C++.

## Optional live model integration
Set server-only OPEN_MODEL_API_KEY (secret) and OPEN_MODEL_ID (authorized OpenRouter model ID) in hosting environment settings and redeploy. Never commit or paste secret keys into source or chat. Each eligible consented hint invokes diagnosis, Socratic generation and model verification sequentially. A daily per-actor cap, timeout, evidence context and output checks apply. Model verification is advisory and can fail; deterministic hints are labeled. No key or live provider response was available in this deployment. Transport behavior was tested with mock replies only.

## Research and safety
See TEST_REPORT.md and aggregate validation JSONs. Historical grade labels are proxies. No human-blinded annotations, real student data, or automated AI grades. Full language execution, separate live learner accounts, broader assignment contracts, retention/deletion and encryption policy, load/security review and educational validation remain future gates. Report exports contain up to the latest 1,000 authorized submissions. PDF uses an ASCII-compatible font and substitutes unsupported Unicode characters.
