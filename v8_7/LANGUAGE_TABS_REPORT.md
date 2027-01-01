# CodeCoach AI V8.7: six programming-language tabs
January 1, 2027.

- Existing Python and C++ labs preserved; added three starter labs each for C, Java, R and Go. Total: 18 labs, three per language.
- Dedicated language tabs within Programming lab filter both practice exercises and class assignments. Available to instructor and learner. Assignment creation, submission, report extraction and language counts recognize all six languages.
- The additional languages are deliberately narrow, deterministic teaching simulators, not native interpreters or compilers. R supports integer-valued addition, subtraction, multiplication and cat output; C, Java and Go support bounded integer expressions, simple declarations and output within exact starter wrappers. Unsupported code abstains. No user code executes.
- Each language has three exercises; deliberate defective starters are included for debugging practice. All six use existing consent-gated tutor adapter. Production OpenRouter settings remain independent of this release; no live model validation claimed.
- 30 Node test methods passed (20 pre-existing plus 10 new), zero failed. Tests included six-language API enrollment, assessments, submission, tutor fallback, XLSX report, authorization and invalid language rejection, all four new language simulators, faulty and corrected starters, and unsupported syntax. Build and JavaScript syntax checks passed.
- External reference check ran the three trusted C starter/corrected examples via GCC C17: 3 passed. Java compiler, R runtime and Go toolchain not available (the installed executable named go is not the Go language toolchain). Their verification is limited to simulator tests. No external defect/generalization claim made. Prior V8.6 independent benchmark limitations unchanged.
- No schema changes, credential changes or changes to access settings.
- Hosted browser smoke test: all six tabs opened and each first-output exercise matched the assignment contract; Java also matched in the owner-authorized synthetic learner demo. A rapid role-switch/navigation race was observed; guarded navigation and exercise changes while a request is pending.
