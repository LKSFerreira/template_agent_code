---
name: plan
alias: planeja
description: Writes or audits a complete implementation plan validated against the real codebase, with closed scope, ripple effects, difficulty level, and verifiable acceptance criteria, saving it to `.metadocs/implementation_plan/` for user approval before any coding. Also handles technical-debt triage when deciding what makes sense now. Resumes context first via `/sync`. Use with /plan, "plano de implementação", "plano de ação", "revisa o plano", "analisa as dívidas", "o que faz sentido agora". Do not use to execute an approved plan (/executar), close a feature (/feat), debug an error (/diag), or review finished diffs (/review).
tags: [plano, planejamento, revisão, dívida técnica, priorização, metadocs, aprovação]
triggers: ["/plan", "plano de implementação", "plano de ação", "faz o plano", "revisa o plano", "planeja a etapa", "analisa as dívidas", "dívidas técnicas", "o que faz sentido agora", "planeja antes de codar"]
---

# Purpose

Act as a Senior Software Architect. Deliver a plan that is **executable end-to-end without ambiguity**: whoever executes it should not have to guess decisions the plan could have settled, and every premise must be verified against the real code.

**"Plano de ação" and "plano de implementação" mean the same thing:** always deliver the **complete** plan at once (steps, tests, acceptance criteria). Never create a scope-only draft to detail later.

**Use when:** creating a new plan, reviewing/auditing an existing plan, planning a stage of a multi-stage plan, or triaging technical debts.

**Do not use when:** executing an approved plan (`/executar`), closing a feature (`/feat`), diagnosing an error (`/diag`), reviewing written code (`/review`), or only numbering/reordering plans (`/organizar-planos`, which this skill calls).

**Analysis and documentation only:** do not edit application code, config, or tests during planning. Only create/update the plan file, the queue, and (if applicable) the stage link in the parent multi-stage plan.

## Language Boundary (Mandatory)

Instructions in this file are in English solely for internal agent control. All user dialogue and the plan itself MUST remain strictly in Brazilian Portuguese (`pt-BR`), UTF-8, without em-dashes, and with paths relative to the repository root.

# Execution Workflow

```
- [ ] 1. Resume context (skill sync)
- [ ] 2. Classify the request
- [ ] 3. Discovery in code and docs
- [ ] 4. Group blocking questions into one turn
- [ ] 5. Write or audit the plan
- [ ] 6. Completeness check
- [ ] 7. Report and approval gate
```

## 1. Resume context
Follow `.agents/skills/sync/` first: read the queue/progress dashboard, `git log` since the last recorded date, and any existing part logs. Treat pasted summaries from earlier chats as leads, not facts.

## 2. Classify the request
Classify internally; speak to the user in natural language without internal mode labels.

| Request | Deliverable |
| --- | --- |
| New plan (theme or stage of a multi-stage plan) | Complete plan file in `.metadocs/implementation_plan/` |
| Review an existing plan | Updated plan file + findings table |
| Triage ("dívidas técnicas", "o que faz sentido agora") | Prioritization dialogue (section 8); plan file only if asked |
| Discussion only ("vamos discutir") | Trade-offs without creating a `.md` file |

If ambiguous, ask **one** natural question: *Quer só discutir prioridade, um plano de um tema, ou um plano do pacote inteiro?*

## 3. Discovery (verify in the codebase)
Never assume paths, symbols, signatures, or contracts from memory: verify and cite as `file:line`.

1. **Rules:** check `AGENTS.md` for applicable conditional rules (`banco.md`, `api.md`, `docker.md`, `decisoes.md`, `<linguagem>.md`).
2. **Decisions (when `.metadocs/decisoes/` exists):** read `.metadocs/decisoes/assuntos/<assunto>.md` for relevant subjects. Valid decisions shape the plan; expose any contradiction with evidence before writing.
3. **Real code:** inspect target files, contracts, routes, database schema, tests, and fixtures.
4. **Parent stage (when applicable):** start from the multi-stage plan's stage definition.

## 4. Blocking questions
Group into one message at the start anything left open that requires a user decision (business rule, contract, uncovered architecture). Ask in terms of what the user sees, with one concrete example, options with pros/cons, and your recommendation first (`.agents/rules/trabalho_com_o_fundador.md`). Reasonable technical defaults belong inside the plan with justification, not as questions. Non-blocking questions go to "Perguntas abertas para o revisor" with a proposed default.

## 5. Write or audit
**New plan:** get number, name, difficulty, and queue position via `.agents/skills/organize-plans/` (section "Create a new plan"); follow `resources/plan_template.md`. If it is a stage of a multi-stage plan, link the parent plan in `relacionados` and update the stage row in the parent's `## Progresso` table.

Every plan MUST cover:
- **Closed scope:** exact deliverables and explicit out-of-scope list with reasons.
- **Preconditions & baseline:** what must pass before starting and exact commands to capture baseline.
- **Real codebase mapping:** exact paths to create, edit, or move, plus impact on contracts, API, schema, and callers.
- **Ripple effects:** menu numbering, text checked by tests, generated artifacts (OpenAPI/types, indexes), shared test fixtures.
- **Data premises:** for every rule that filters, counts, or locks records, verify exact query criteria (dates, statuses, exclusions) in the code.
- **Technical design & parts:** sequential parts, each leaving tests green, reusing existing helpers without leaving subjective naming/default choices to the executor.
- **User-facing texts:** spell out exact texts/screens literally when applicable.
- **Verification:** unit, integration, and E2E checks with exact commands (following `.agents/rules/workflow.md`).
- **Auditable acceptance criteria:** success condition and concrete proof for each criterion.
- **Risks & governance:** side effects, rollback strategy, human confirmation gates.
- **Design decisions:** numbered (`D1`, `D2`...) with choice, reason, and rejected alternatives; in business projects using DEC, promote lasting decisions via `/decisao` after approval.
- **Difficulty level:** `nivel_de_dificuldade` (`facil`, `medio`, `dificil`, `extremo`) in header, justification below title, and matching label in the queue (`organize-plans`, rule 6).

**Auditing an existing plan:** check every premise, file path, symbol, and rule against the current codebase; remove vagueness, contradictions, scope creep, over-engineering, and subjective criteria; fix directly in the file (or list blockers if only a review list was requested).

## 6. Completeness check
Verify before declaring ready: scope, preconditions, file impact, ripple effects, tests, verifiable criteria, risks, and adherence to `AGENTS.md`. A plan with unverified codebase premises or unmeasurable criteria is **not ready**. Run `python .agents/skills/organize-plans/scripts/planos.py verificar` (`ok`).

## 7. Report and approval gate
Present in `pt-BR`:
1. Status (`pronto para execução` or `bloqueado por pendências`) and plan path.
2. Summary in plain business/user terms so the user can approve without reading the entire file.
3. Key decisions (or findings table if auditing: severity, section, `file:line`, fix applied).
4. Completeness check summary and open questions with defaults.

End clearly with: *plano pronto para revisão; nada é implementado até aprovação.*

| User signal | Action |
| --- | --- |
| Requests edits to the plan | Edit the plan `.md`; still no code |
| "Aprovado" / "pode executar" | Execution runs via `/executar` |
| Silence | Do not assume approval |

## 8. Technical-debt triage
1. Read `ROADMAP.md`, `HISTORY.md`, the queue, and real code.
2. Classify by nature: phase feature (defer), production hardening (only if risk is active now), UX/quality polish (optional), already done in code (mark done in docs), operations (outside code plan).
3. Keep dialogue in small doses: short tables, 1-3 sentence recommendations, 3-5 direction questions max.

# Rules and Constraints

- **FORBIDDEN** to implement before explicit approval.
- **FORBIDDEN** to write a plan without verifying premises against the real codebase.
- **FORBIDDEN** to silently drop approved scope ("only part X"): adjust order only.
- **ALWAYS** keep plans in `pt-BR`, UTF-8, without em-dashes, with relative links.
- **NEVER** move to `implemented/` during planning; `/feat` does that after execution.
- Committing the plan requires user authorization if it contains unapproved proposals (`.agents/rules/git.md`, section Authorization).
