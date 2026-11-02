---
name: plan
alias: planeja
description: Analyzes technical debts or a work package, prioritizes what makes sense now, drives the dialogue in small doses, and writes the implementation plan to `.metadocs/implementation_plan/` for human review before any coding. Use with /plan, "plano de implementação", "analisa as dívidas", "o que faz sentido implementar agora". Do not use for a concrete error (/diag), a diff review (/review), or closing a finished feature (/feat).
tags: [plano, planejamento, dívida técnica, priorização, metadocs, review-gate, implementação]
triggers: ["/plan", "plano de implementação", "plano de ação", "faz o plano", "analisa as dívidas", "dívidas técnicas", "o que faz sentido agora", "planeja antes de codar", "implementation plan"]
---

# Purpose

Act as a Tech Lead. This skill formalizes the flow:

1. **Understand** what is open (debts, backlog, or a requested theme).
2. **Prioritize** what makes sense **now** (product moment is not the full checklist).
3. **Dialogue** without overloading (small doses, a few direction questions).
4. **Write the plan** in `.metadocs/implementation_plan/` with what / why / how / decisions.
5. **Stop** for human review. **Code only after explicit approval.**

"Plano de ação" and "plano de implementação" mean the same thing. When either is requested, deliver the **complete** plan at once (steps, tests, acceptance criteria). Never create a file with scope only to detail later: it adds a review round without value.

The cycle closes with `/feat` when the implementation is done.

**Use when:** the user asks for a plan, wants to prioritize debts or backlog, or is about to start a change large enough to need a decision before coding.

**Do not use when:**

| Situation | Skill |
|:---|:---|
| Check-up of repo/roadmap state, without a delivery plan | `/sync` |
| Concrete error → cause → targeted fix | `/diag` |
| Review of code already written | `/review` |
| Closing a finished feature and promoting the plan | `/feat` |
| Planning or running tests for a change | `/tests` |
| Number, name, or queue of a plan | `/organize-plans` |

## Language Boundary (Mandatory)

Instructions in this file are in English solely for internal agent control. All user dialogue and the plan itself MUST remain strictly in Brazilian Portuguese (`pt-BR`), UTF-8, with links relative to the repository root.

# Prerequisites

- A repository with `.metadocs/`; create `implementation_plan/` if missing.
- Preferably `ROADMAP.md` and `HISTORY.md`.
- The user does not need to repeat the flow: `/plan` or an equivalent phrase is enough.

# Execution Workflow

## Phase 0 - Classify the request

Classify internally. **Never expose labels like "mode A/B/C"** to the user; speak in natural language.

| Request type (internal) | What the user usually says | What to deliver |
|:---|:---|:---|
| **Triage** | "dívidas técnicas", "o que faz sentido agora" | Prioritization dialogue; plan file **only if asked** |
| **Package** | "planeja esses 4 itens", an already chosen list | Complete plan in `.metadocs/implementation_plan/` |
| **Single theme** | "planeja a autenticação" | Focused plan on that theme only |
| **Conversation only** | "vamos discutir", "ainda sem plano" | Prioritization and trade-offs; **do not** write a `.md` until asked |

If ambiguous, ask **one** natural-language question, for example: *Quer só discutir prioridade, um plano de um tema, ou um plano do pacote inteiro?*

## Phase 1 - Discovery (mandatory before giving opinions)

1. Read the sources of progress: `ROADMAP.md`, `HISTORY.md`, `.metadocs/implementation_plan/README.md` (the queue), and any technical summary in `.metadocs/`.
2. Cross-check with the **real code** (do not trust the checklist alone): cited paths, env, tests, Docker files when relevant.
3. Separate items by **nature** (mandatory in triage):

| Nature | Examples | Treatment |
|:---|:---|:---|
| Phase feature | new module, new screen | Defer to the roadmap phase |
| Production hardening | secrets, rate limit, backups | Only if the risk materializes **now** |
| Quality / UX | alerts, light timeouts | Optional if a demo or field use is imminent |
| Already done in code | features present but still listed as open | **Mark as done** in docs; do not reimplement |
| Operations (not code) | running a matrix, archiving folders | Outside the feature plan |

Flag outdated docs (stale) versus real debt.

## Phase 2 - Prioritization dialogue (anti-overload)

- Prefer **short tables** and recommendations in 1-3 sentences.
- Offer **options**, not 20 equal items.
- Map **risk × moment** (high value now versus deferring consciously).
- End with **direction questions** (at most 3-5), not a monologue.
- If the user says it was too much: **reduce**, one theme per message.

"Do now" criteria:

1. Real risk in the current environment.
2. Unblocks a demo/field use or avoids a cheap deployment trap.
3. Low effort and little coupling with the next product phase.
4. Does not take the priority phase's time without the user's conscious decision.

Do not implement code in this phase.

## Phase 3 - Lock the scope

Before writing the plan to disk:

1. Confirm with the user the **package**, always named by subject (never by letter-and-number codes).
2. List the **explicit out-of-scope** items.
3. Only then create or update the plan file.

"Just mark X as done in the ROADMAP" is **documentation hygiene**: do it without a full plan.

## Phase 4 - Write the plan

1. Get number, name, and queue position from `/organize-plans` (section "Create a new plan"): the file is `IP-NNNN_assunto.md` and the plan enters the queue in `.metadocs/implementation_plan/README.md`.
2. Use `resources/plan_template.md` (copy the structure and fill with repository facts). Scale it to the size of the work (see the template).
3. Minimum mandatory content: header with `status: proposto`, context and motivation, objectives and **non-objectives**, audited baseline, design decisions with justification, how to implement (files, steps, tests), delivery order, acceptance criteria, risks, open questions for the reviewer.
4. When the project records ADRs (the folder `.metadocs/architecture_decision_record/` exists), a decision with real alternatives and lasting consequence becomes an ADR and the plan links to it instead of repeating it.
5. **Do not** promote to `implemented/` here; that is `/feat` after the code.
6. Run `planos.py verificar` (see `/organize-plans`).

When finished, tell the user the **path** and a 5-10 line summary. State clearly: *plano pronto para revisão; sem implementação até aprovação.*

## Phase 5 - Approval gate (critical)

| User signal | Action |
|:---|:---|
| Corrects the plan / "muda a decisão D2" | Edit the plan `.md`; **still no code** (except an explicit hotfix) |
| "Aprovado" / "pode implementar" / "executa o plano" | Update `status` to `aprovado`/`em_execucao` and implement only the **approved scope** |
| "Aprovado só a etapa 1 e 3" | Implement that cut; update the plan with the effective scope |
| Silence | Do not assume approval |

During implementation (after approval):

- Follow the order and decisions of the approved plan.
- Material deviation → stop and realign (update the plan).
- Validate with tests/lint suitable for the stack.
- Version control follows `.agents/rules/git.md` (section Authorization); push and PRs only when the user asks.
- When finished, guide or run `/feat` to promote the plan.

## Phase 6 - Related hygiene (when applicable)

- Mark as done (`[x]`) in `ROADMAP.md` the tasks **proven** done in the code.
- Do not invent progress.
- Do not widen the scope "while at it" without a request.

# Confirmation Gates

Stop and ask the user before:
- Writing a plan file when the request was triage or conversation only.
- Implementing anything: approval must be explicit.
- Changing the order of the queue in a way that moves an already approved plan.
- Committing, pushing, or opening a Pull Request.

# Rules and Constraints

1. **FORBIDDEN** to implement the planned package **before** explicit approval (except a punctual hotfix the user asks for).
2. **FORBIDDEN** to treat every open debt as "do now".
3. **FORBIDDEN** a generic plan without a baseline in the code (or without declaring what was not audited).
4. **ALWAYS** separate: phase feature × production × UX × stale docs × operations.
5. **ALWAYS** list out-of-scope items and acceptance criteria.
6. **NEVER** copy the plan to `implemented/` without `/feat`, code, and validation.
7. Keep the dialogue **in small doses** when the theme is large: triage → choice → plan.

# Definition of Done

- [ ] The plan file exists with a valid header, complete content, and queue position.
- [ ] `planos.py verificar` prints `ok`.
- [ ] Out-of-scope items and acceptance criteria are listed.
- [ ] The user was told the path and the summary, and no code was written before approval.
