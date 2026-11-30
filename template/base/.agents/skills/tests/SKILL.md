---
name: tests
alias: testes
description: Plans, scaffolds, and executes automated unit, integration, database-isolation, and E2E test suites, linters, coverage reports, and regression checks tailored to the project stack.
tags: [tests, validation, quality, coverage, unit, integration, e2e, pytest, jest, vitest]
triggers: ["/tests", "roda os testes", "testa", "cria teste", "suíte de testes", "validação", "coverage", "tests"]
---

# Purpose

Use this skill whenever authoring, updating, or executing unit, integration, or end-to-end tests, linting suites, typecheckers, or runtime validation workflows, balancing **fidelity** (real schemas, constraints, edge cases) with **speed** (targeted runs during development, transaction/savepoint isolation).

## Language Boundary (Mandatory)

Instructions in this file are in English solely for internal agent control. All test execution summaries, test docstrings, failure reports, and user dialogue MUST remain strictly in Brazilian Portuguese (`pt-BR`).

# Execution Workflow

1. **Stack and Tooling Discovery:**
   - Inspect manifest scripts (`package.json`, `pyproject.toml`, `pom.xml`, `Makefile`, `Cargo.toml`) and `.agents/rules/workflow.md` ("When to run which tests").
   - Identify active testing frameworks (e.g., `pytest`, `vitest`, `jest`, `JUnit`, `go test`).

2. **Determine Testing Strategy & Isolation Level:**
   - **Targeted Unit Tests (0 ms DB cost):** Pure domain logic, validators, calculations, state machines, static/guard tests (including `.agents/rules/tests/`).
   - **Transaction/Savepoint Integration Tests (fast):** Repository, constraint, trigger, and service tests against the real database schema wrapped in a transaction/savepoint rolled back at the end of each test instead of recreating databases per test.
   - **Committed / Concurrency Integration Tests:** Only when cross-connection `COMMIT` visibility or HTTP round-trips are part of the behavior under test. For concurrency tests, use deterministic barriers/events (`threading.Barrier` or equivalent), never `time.sleep`.
   - **UI / E2E Validation:** Critical user journeys, accessibility, and error boundaries.
   - **Infrastructure / Docker:** Validate compose configs and container health checks.

3. **Execute Real Test Commands:**
   - During development, run only targeted tests for what changed plus fast unit/guard tests; run the full suite once before delivering or committing application/migration/Docker changes (`.agents/rules/workflow.md`).
   - Use real tool runners:
     - Python: `uv run pytest` (or `pytest` if the project does not use `uv`)
     - Node: `npm test` / `npm run test:coverage`
     - Java: `mvn test` / `./gradlew test`
     - Go: `go test ./...`
     - Rust: `cargo test`
   - In containerized projects, execute test runners inside the container via `bash dev.sh exec <test_command>`.

4. **Analyze and Report Results:**
   - Summarize exact commands run, pass/fail counts, duration, and what was not run, in `pt-BR`.
   - If tests fail, report the exact failing test, failure assertion, and traceback.

# Rules and Constraints

- **Real Execution Only:** NEVER simulate, hallucinate, or mock test results in text without executing real commands.
- **Never Cut Edge Cases:** Do not skip constraints, failure cases, or parametrized scenarios for speed; speed comes from isolation (`SAVEPOINT`/`ROLLBACK` and module-scoped heavy setup), not weaker assertions.
- **Explicit Blockers:** If tests cannot run due to missing local runtimes or external database dependencies, explicitly report the blocker in `pt-BR`.
- **Maintain Coverage:** New feature code must be paired with corresponding unit or integration test cases.
