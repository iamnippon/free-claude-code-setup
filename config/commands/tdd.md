---
description: Build or fix something test-first, so the tests catch mistakes. Usage: /tdd <what to build or fix>
argument-hint: <what to build or fix>
---
Task: $ARGUMENTS

Work test-first, with as few test runs as possible:
1. Find how this project runs its tests (README, package.json, pyproject.toml, Makefile, test folder). If none, use the standard tool for the language.
2. Write the tests for ALL of the wanted behaviour (and each bug) in one go. Run them once and check they fail for the right reasons.
3. Change the code (never the tests) until they pass. If a run fails, fix everything it shows before running again.
4. Finish with ONE full test-suite run, plus the project's build/lint/type check if it has one.
5. Reply briefly: what you changed, the tests you added, and the final result line of the test run.
Rules: never delete or weaken a test to make it pass; use quiet test output; read only the files you need.
