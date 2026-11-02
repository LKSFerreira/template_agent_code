---
name: english_name
alias: portuguese_alias
description: One sentence in English saying what the skill does and when to use it. Add "Do not use for ..." when a neighbor skill could be confused with it.
tags: [keyword-1, keyword-2, keyword-3]
triggers: ["phrase the user would say in pt-BR", "alternative phrase", "/command"]
---

# Purpose

State the goal in one or two sentences and the situation that activates it.

**Use when:** concrete situations where this skill applies.

**Do not use when:** situations that look similar but belong to another skill or to a plain answer. Name the other skill when there is one.

## Language Boundary (Mandatory)

Instructions in this file are in English solely for internal agent control. All user interaction, generated code, comments, commit messages, PR descriptions, and project documentation MUST remain strictly in Brazilian Portuguese (`pt-BR`).

# Prerequisites

- State required tools, files, and project state before starting.
- If something is missing and cannot be inferred from the repository, ask the user in `pt-BR` instead of guessing.

# Inputs

List what the skill needs from the user or the repository (target path, name, scope, stack). For each input that is missing, either state its default or say "ask".

# Execution Workflow

1. **Inspect before changing:** read the files the skill will touch and confirm the real state of the project.
   - Run `scripts/setup_environment.sh` when the skill depends on it. If it fails, stop and report the root cause in `pt-BR`.

2. **Plan the change:** state in one line what will be created or modified. For anything beyond the skill's own scope, stop and confirm with the user (see Confirmation Gates).

3. **Execute:**
   - Follow the schema in `examples/base_architecture.json` faithfully.
   - Start from `resources/template.md` when generating a document.
   - Prefer scripts in `scripts/` over free-form commands for anything that must be deterministic.

4. **Verify:** run the checks that prove the result (tests, lint, build, validation script, or reading the generated file). Do not report success without evidence.

5. **Report:** summarize in `pt-BR` what changed, which checks ran, and what remains open.

# Confirmation Gates

Stop and ask the user before:
- Overwriting, deleting, or renaming existing files.
- Changing anything outside the paths this skill owns.
- Running commands that affect shared state (database, remote repositories, deployments, installed global tools).
- Committing anything with impact, pushing, tagging, or opening a Pull Request, as defined in `.agents/rules/git.md` (section Authorization).

# Rules and Constraints

- **Do:** keep every change inside the skill's scope; reuse existing project conventions; cite file paths relative to the repository root.
- **Do not:** invent facts, paths, commands, or APIs that were not verified in the repository; leave placeholders (`TODO`, `<...>`) in the final output; widen the scope "while at it".
- **Safety:** compare against the existing content before changing user configuration; keep secrets out of files and logs.
- **Determinism:** the same input must lead to the same result. If a step depends on judgment, describe the criteria.

# Definition of Done

The skill is finished only when all of these hold:
- [ ] The requested artifact exists in the right place and matches the schema or template.
- [ ] The verification step ran and its result is reported.
- [ ] No file outside the declared scope was changed.
- [ ] The final report to the user is in `pt-BR` and lists open items, if any.

# Error Handling

- *Permission denied* on a script: run `chmod +x` on that script only, then retry once.
- Missing dependency: report which one, how to install it, and stop. Do not install global tools without confirmation.
- Unexpected state (file already exists, divergent content): stop, show the difference, and ask.
