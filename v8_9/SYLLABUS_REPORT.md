# CodeCoach AI V8.9 — supplied syllabi integration
January 1, 2027

## Scope
All 14 independently structured, user-supplied syllabi are associated with their exact language sections: C, C++, Java, Python, JavaScript, TypeScript, Go, Rust, C#, PHP, Ruby, Kotlin, Swift, SQL. The original course title, description, prerequisites, the three phase titles and 200 topic entries in order, 28 mini-projects, 14 capstone descriptions and 14 tools/resources lists were transcribed into structured records. Mini-projects are separated into two list items; Markdown escapes literal angle brackets for display fidelity. R remains in the existing 15-language catalog with its three prior learning modules but has no supplied full syllabus.

Each of the 14 languages now opens its Syllabus by default, with navigation to Basics, Intermediate and Advanced. The learning levels expose their corresponding syllabus topics and retain their existing lessons, quizzes and introductory labs. The course plan is downloadable independently as Markdown, with distinct filenames for C, C++ and C#. Both existing roles can view and download; all endpoints are protected by the existing authentication.

## Verification
- 57 Node application tests passed; 0 failed. 41 existing tests were rerun, and 16 tests added: syllabus count and structure validation (200 topic entries, two projects per language, 42 phase lists), 14 authenticated curriculum/download tests with full text inclusion and correct filename, and invalid-language/identity/synthetic-role checks.
- Build, client JS syntax and Worker syntax checked.
- CodeCoach preserves 45 existing learning modules and 27 introductory simulator labs; no new native compiler, project implementation, executable lab per syllabus topic, grading or live LLM integration claimed. The new syllabi describe course coverage and project goals, not proof that every topic is already implemented interactively. No database migration, access expansion or credential changes.

## Access
The updated application uses the existing owner-private Site. Source is additive in v8_9, continuing to preserve prior release paths. The application has a separate full syllabus view for each of the supplied 14 languages, and the existing R section remains available.
