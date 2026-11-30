---
name: execute
alias: executa_plano
description: Executes an approved implementation plan end-to-end, one part at a time, with baseline capture, targeted tests for what changed, evidence in `.tmp/`, and per-part execution logs inside the plan, stopping for user review and commit approval at the end of each part. Resumes repository context first via `/sync`. Use with /executar, "executa o plano", "segue o plano", "pode seguir", "continua a parte N", "implementa o IP-NNNN".
tags: [execução, implementação, plano aprovado, partes, evidências, commit por parte]
triggers: ["/executar", "executa o plano", "segue o plano", "pode seguir", "continua", "implementa o plano", "executa a parte"]
---

# Purpose

Act as a Senior Software Engineer with technical autonomy to execute an **approved** plan: Clean Architecture, Clean Code, readability, and strict verification, always obeying the project's rules. Deliver complete, tested code with every acceptance criterion backed by evidence.

**Use when:** the user approved a plan and asks to execute it; says "pode seguir" for the next part; or calls `/executar` alone to resume where work stopped.

**Do not use when:** writing or reviewing a plan (`/plan`), closing a finished delivery (`/feat`), or investigating an ad-hoc bug outside a plan (`/diag`).

## Language Boundary (Mandatory)

Instructions in this file are in English solely for internal agent control. All user dialogue, execution logs inside the plan, commit proposals, and reports MUST remain strictly in Brazilian Portuguese (`pt-BR`).

# Task Selection

1. **With explicit user instruction** (plan, part, or slice): follow the user's instruction.
2. **Without instruction** (`/executar`, "continua", "pode seguir"): pick the "Próximo passo exato" from the active multi-stage plan's `Onde paramos` (read via `/sync`) or the highest-priority approved plan in `.metadocs/implementation_plan/README.md`.

Each session covers **one part of the plan**, unless the user explicitly asks otherwise. At the end of the part, stop and ask for review and commit authorization.

# Execution Workflow

```
- [ ] 1. Resume context (skill sync)
- [ ] 2. Verify approval and mark start
- [ ] 3. Group blocking questions into one turn
- [ ] 4. Preconditions and baseline capture
- [ ] 5. Implement the part, testing what changed
- [ ] 6. Final verification of the part
- [ ] 7. Record execution in the plan (and update multi-stage dashboard if applicable)
- [ ] 8. Report in two layers and stop for review and commit
```

## 1. Resume context

Follow `.agents/skills/sync/`. Focus on: `git log` since the last recorded date (recent commits override stale plan notes), previous `"Execução da Parte N"` records inside the plan (pitfalls and deviations), and rules required by this part (database, API, Docker, language).

## 2. Approval and clean tree

Only execute a plan approved by the user (in the header, status section, or conversation). Without approval, stop and ask before editing anything.
- When starting an approved plan: set `status: em_execucao` in the plan (and if it belongs to a multi-stage plan, update that stage row to `🔄 em execução` with `Começou`).
- Check `git status`: before starting a plan, the working tree should be clean/committed (`.agents/rules/git.md`, section Authorization). If pending changes exist, propose committing first or warn about risks if the user prefers starting anyway.

## 3. Blocking questions

Combine into a single message at the start anything left open by the plan that would block implementation. Present each question in terms of what the user sees, with a concrete example, options, and the recommendation first (`.agents/rules/trabalho_com_o_fundador.md`). Things covered by the plan or clear standards do not become questions.

## 4. Preconditions and baseline

Validate the plan's preconditions and capture the baseline **before editing**: run the relevant tests that the part will affect and save output to `.tmp/<plan_slug>/parteN_linha_de_base.txt`.

## 5. Implement

- **Closed scope:** stick strictly to the plan. Findings outside scope go to the report only (unless fixing them is required to satisfy an acceptance criterion, in which case highlight them in the report).
- **Verify every edit:** carefully inspect automated or bulk replacements for encoding, diacritics, and unintended matches.
- **Generated artifacts:** regenerate derived files (OpenAPI contracts, frontend types, indexes, generated docs) with the project's tooling, never by hand.
- **Tests during development:** run only targeted tests for what changed (`.agents/rules/workflow.md`, "When to run which tests").
- **Uncovered product decisions:** stop and ask with a real example, options, and recommendation first. Technical details inside the plan are decided and recorded in the part log.
- **External downloads or public actions:** guide the user step by step rather than altering host/production setup silently.

## 6. Final verification of the part

Run the project linter/formatter on modified files, the relevant test suites (full suite when code/migrations/Docker changed, per `.agents/rules/workflow.md`), and any part-specific check. Save outputs in `.tmp/<plan_slug>/`. Never claim "verified" without listing exactly what ran and what did not run.

## 7. Record execution

Context can be compacted at any time: the next session resumes from files, not chat memory. At the end of each part:

1. **In the plan file**, add `"Execução da Parte N (AAAA-MM-DD)."` right under the part, numbered: what was done, deviations from the plan and why, user decisions made during the session, non-obvious code pitfalls (`file:line`), out-of-scope findings, and verification numbers/evidence paths.
2. **In the multi-stage plan (if the part belongs to one):** run `python .agents/skills/organize-plans/scripts/planos.py onde-paramos ...` to update `Onde paramos` and prepend a new entry to `Diário de execução` (never edit those lines by hand).
3. Record any tool or environment configuration change made during the session, with its version.

## 8. Report and stop

Deliver the report in two layers (`.agents/rules/trabalho_com_o_fundador.md`):
1. **In plain words:** what changed for the user, why, and a real example.
2. **Technical layer:**
   - Acceptance criteria status (passed/failed) with evidence paths.
   - Files created, modified, or moved, and technical decisions.
   - Verification results compared to the baseline.
   - Out-of-scope findings (`file:line`), contradictions, and manual next steps.

With the part's tests green, **stop** and ask the user for review and commit authorization. Next part starts only after explicit `"pode seguir"` / approval. On the final part, promote the plan with `/feat`.

# Rules and Constraints

- **Never** execute an unapproved plan or silently drop approved scope.
- **Never** commit, push, tag, or open a PR without explicit authorization (`.agents/rules/git.md`).
- **Stop only** on failed preconditions, explicit human gates in the plan, or uncovered product/destructive decisions.
- **Never** hand-edit generated artifacts.
