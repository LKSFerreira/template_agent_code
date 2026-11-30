---
name: sync
alias: sincroniza_contexto
description: Resumes repository context autonomously without relying on pasted chat summaries. Reads progress in the active multi-stage plan or implementation queue, inspects git log and git status since the last recorded date, opens the current plan with its execution logs, checks relevant decisions and local environment state, and returns a verified summary with any drift. Use at the start of a new chat, with /sync, "onde paramos", "retoma o contexto", "status do projeto", and always as the first step of /plan and /executar.
tags: [context, synchronization, audit, status, roadmap, onboarding]
triggers: ["/sync", "novo chat", "sincroniza", "onde paramos", "retoma o contexto", "retomar", "status do projeto", "contexto"]
---

# Purpose

A new session's context comes from the **repository**, never from memory or pasted text from a previous chat. Everything needed to continue lives in the plans (`Onde paramos`, `Diário de execução`, `"Execução da Parte N"`), decisions, and Git history. This skill reads those sources in order and cross-checks them against reality.

**Use when:** starting a new chat, when the user asks where work stopped, and always as step 1 of `/plan` and `/executar`.

**Do not use when:** writing/revising a plan (`/plan`), executing an approved plan (`/executar`), or diagnosing a bug (`/diag`).

## Language Boundary (Mandatory)

Instructions in this file are in English solely for internal agent control. All status reports, audit summaries, drift lists, and user dialogue MUST remain strictly in Brazilian Portuguese (`pt-BR`).

# Task Selection

Determine the task from these two sources in order:

1. **User gave an explicit instruction** (before or when calling `/sync`): follow the user's instruction and gather context for **that** task (plan, part, files, related decisions). If the instruction contradicts recorded state (for example, an unapproved plan or an uncommitted prior part), state the contradiction in one line and follow the instruction unless there is data-loss risk.
2. **User gave no extra instruction** (`/sync`, "onde paramos", "continua"): the task is `"Próximo passo exato"` in `Onde paramos` of the active multi-stage plan, or the top approved/in-progress plan in `.metadocs/implementation_plan/README.md`.

If the next step depends on user action (review, commit, plan approval), state that clearly in one line with what is needed to proceed.

# Execution Workflow

## 1. Rules
Read `AGENTS.md` and the rules marked "always" (`code.md`, `workflow.md`, `trabalho_com_o_fundador.md`, and `ensino.md` in study projects). Load conditional rules (`banco.md`, `api.md`, `docker.md`, `decisoes.md`, `<linguagem>.md`) when relevant.

## 2. Where work stopped
- Check `.metadocs/implementation_plan/README.md` (the implementation queue).
- If the repository has an active multi-stage plan (a plan with `## Progresso`), read its `## Progresso` section (`Onde paramos`, situation, exact next step, blockers, stage table) and the latest entries in `## Diário de execução`.
- Also inspect `ROADMAP.md` and `HISTORY.md` (and `README.md` + stack manifest such as `pyproject.toml`, `package.json`, `go.mod`, `Cargo.toml`, `pom.xml` when needed).

## 3. Git state
Run:
```bash
git log -n 15 --oneline
git status --short
git branch --show-current
```
When `Onde paramos` has a date `AAAA-MM-DD`, also check `git log --oneline --since="<AAAA-MM-DD>"`. Commits after `Onde paramos` or unexplained uncommitted files count as **drift** and must be highlighted.

## 4. Current plan
If the request or queue points to an `IP-NNNN` plan:
- Read its YAML header (`status`, `nivel_de_dificuldade`, `relacionados`, `pendencias`).
- Read any `"Execução da Parte N"` records already written in the plan.
- Read open vs answered review questions and linked documents.

## 5. Decisions and project docs
- In business projects with `.metadocs/decisoes/`, read `.metadocs/decisoes/README.md` and the subject pages (`.metadocs/decisoes/assuntos/<assunto>.md`) relevant to the current work.
- In study projects, read `.metadocs/learning/glossario.md` and the `"Onde paramos"` section of the latest module in `.metadocs/learning/apostila/`.

## 6. Local environment (when applicable)
If the project uses Docker, check `docker ps --format '{{.Names}} {{.Status}}'` to confirm whether required services/databases are running.

## 7. Summary report
Present a concise summary in `pt-BR`:
- **Onde paramos:** confirmed state with commits/dates.
- **A tarefa:** user instruction or exact next step from the queue/dashboard.
- **Divergências:** differences between repository reality and docs (or "Nenhuma").
- **Em aberto:** unanswered questions and proposed defaults, if any.

When called from `/plan` or `/executar`, keep the summary short and continue directly into the calling skill. When called alone without extra instructions, either state what user action is awaited or continue into the next step if appropriate.

# Rules and Constraints

- **Read-Only by Default:** Do not modify source code during synchronization unless the user explicitly asks for an immediate fix.
- **No Hallucinated Progress:** Report only what is proven by files and Git.
- **Pasted context is a lead, not truth:** Verify every claim from pasted previous chats against the steps above and report discrepancies.
