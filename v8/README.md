# V8 classroom workflow foundation (local prototype)

This is a runnable API foundation, not a production or classroom-ready deployment. Python source is stored in a local SQLite database, analyzed by the resource-limited static worker, and never executed. No real LLM calls, automated grades, C++ runtime, LMS connection, or public deployment. Instructor review is required for scores.

## Run on a trusted local machine

```sh
python -m pip install -r v8/requirements.txt
python v8/serve.py --db /absolute/private/codecoach.db --provision instructor instructor
python v8/serve.py --db /absolute/private/codecoach.db --provision learner learner
python v8/serve.py --db /absolute/private/codecoach.db
```

Use the interactive API docs at http://127.0.0.1:8088/docs. Provision credentials interactively, use synthetic data only, and keep the DB outside Git. Instructor creates a class, enrolls learners, creates assignments, reviews submitted evidence and enters grades; learners list their assignments, submit Python source, view only their own submissions and instructor feedback. Repeat submissions are retained. Run `cd v8 && python -m unittest -v test_v8`.

## Classroom readiness gates

1. Require institutional identity/SSO or approved private identity, TLS, rate limits, CSRF protection for browser flows, transactional migrations, encrypted storage/backups, audit trails, retention/deletion and accessibility. Basic auth is local testing only. Resource limits alone are not a security sandbox; deploy a separately isolated source analysis worker with network and filesystem restrictions.
2. Build dedicated learner/instructor web UI, assignment contracts, formative hint-first tutor and code clinic, verified rubric, review queue, reports and class-level analytics. Add C++ static diagnostics (never run arbitrary submissions absent a separately validated sandbox).
3. Add authorized LLM provider only after consent/data handling review; keep no-network default and verify evidence references and abstention. No unreviewed AI grading.
4. Conduct independent annotation, false-positive/negative review, load testing, privacy review, accessibility and browser E2E tests with synthetic accounts. Then run controlled instructor-approved CMPSC 204/201 pilot and evaluate learning outcomes separately.
