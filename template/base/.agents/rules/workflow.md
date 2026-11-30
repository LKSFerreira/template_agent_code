---
trigger: always_on
description: Standard development workflow, targeted vs full test execution, verification before reporting, and runtime path verification.
---

# Project Workflow

Control instructions are in English; project documentation and user dialogue stay in Brazilian Portuguese (`pt-BR`).

## Principles

- Diagnose before editing.
- Plan substantial changes before execution.
- Implement only the requested scope.
- Validate with tests, build, lint, or static checks whenever applicable.
- Preserve existing changes that may have been made by the user.

## Stages

1. **Discovery:** read applicable rules, metadocs, and affected files.
2. **Plan:** define approach, risks, and validation.
3. **Execution:** apply small, cohesive changes.
4. **Verification:** run checks matching the stack and change scope.
5. **Delivery:** summarize changes, exact validation run, and open items.

## When to run which tests

Running the full test suite on every minor edit slows down delivery. Match the test scope to the moment:

| Moment | What to run |
| --- | --- |
| During development | Only tests for what changed: the test file of each modified module, tests covering callers of modified functions, and fast unit tests. |
| Cross-cutting change (database schema, shared UI component, global navigation/routing) | All affected groups: integration journeys, database tests, and UI tests. |
| Before delivering or committing changes in source code, migrations, Docker, frontend, or integration/E2E suites | The full project test suite once, as the final guarantee. |
| Before committing changes only in rules, skills, documentation, helper scripts, or unit tests | Rules/skills guard tests and fast unit tests (full integration suites would test untouched code). |

## Verify before reporting

- Any change in source code or test files MUST run the fast unit/guard test suite before claiming anything is verified, even for text, comment, or citation replacements.
- If the project exposes generated contracts or derived artifacts (for example, OpenAPI schemas, frontend types, generated indexes), regenerate them whenever their sources change.
- **Never report "verified" without listing exactly what ran and what did not run.**

## Verify against the production/runtime path

Before reporting a bug or architectural finding, check the actual production composition or entry point configured by the project, not just a test fallback or mock setup. Cite the exact `file:line` of the runtime wiring (or a test using it); without that confirmation, mark the finding as "to be confirmed".

## Never edit a running shell script

Shell interpreters read scripts in chunks as they execute. Editing a test or build script while it is running shifts byte offsets and causes syntax or execution errors. If you spot a defect in a running script, note it, wait for the run to finish or stop it, and only then edit and re-run.

## Blockers

Stop and align with the user when a task requires a product decision, missing credentials, unavailable external services, or an unrequested destructive action.
