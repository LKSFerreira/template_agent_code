---
name: organize-plans
alias: organiza_planos
description: Numbers, names, orders, and moves implementation plans in `.metadocs/` with the `IP-NNNN_` prefix, maintains the implementation queue, difficulty level, and multi-stage progress dashboard, and verifies all rules. Use whenever a plan is created, its priority changes, it is promoted to `implemented/`, discontinued, or when resuming/updating a multi-stage plan. Do not use to write the plan body (that is `/plan`) or to close a finished delivery (that is `/feat`).
tags: [plano, numeração, metadocs, fila, organização, nomes, prioridade, progresso]
triggers: ["/organizar-planos", "organiza os planos", "numera o plano", "cria o plano", "novo plano", "muda a prioridade", "fila de implementação", "descontinua o plano"]
---

# Purpose

Keep implementation plans organized without relying on conversation memory. This skill owns the **name**, **number**, **status**, **difficulty**, **folder**, **queue position**, and **multi-stage progress dashboard** of every plan in `.metadocs/implementation_plan/` and `.metadocs/implemented/`. The plan content is written by `/plan`; execution is handled by `/executar`; closing a delivery is done by `/feat`.

**Use when:** creating a plan, changing priority, promoting/discontinuing/discarding a plan, updating a multi-stage plan dashboard, renaming a non-compliant plan, or organizing a batch of plans.

**Do not use when:** writing the plan body (`/plan`), executing an approved plan (`/executar`), or documenting a finished feature (`/feat`).

## Language Boundary (Mandatory)

Instructions in this file are in English solely for internal agent control. All user dialogue, plan content, queue text, progress updates, and reports MUST remain strictly in Brazilian Portuguese (`pt-BR`).

# Prerequisites

- A Git repository with `.metadocs/implementation_plan/` and `.metadocs/implemented/`. Create the folders and the queue file (`implementation_plan/README.md`) if they do not exist.
- Python 3.10 or newer and Git in `PATH` (scripts use only the standard library).
- Header rules in `.agents/rules/metadocs.md`.

# Rules

## 1. Name: `IP-NNNN_assunto.md`

- `IP` = implementation plan. `NNNN` = four-digit number.
- `assunto`: up to **7 words** in lowercase `snake_case`, without accents, saying **what the plan is about**. Connectives (`de`, `e`, `da`, `para`...) do not count. Example: `IP-0047_sistema_unico_postgresql.md`.
- **Forbidden:** letter-and-number planning codes in the subject (`h2`, `pr3`, `s1`, `v1`...). The name states the subject, never a temporary code.
- No vague names (`ajustes`, `melhorias`, `tudo`): the name must make clear what the plan does.

## 2. Number: identity, never priority

- The number is born with the plan and **never changes**. Changing priority, status, or folder does not rename the file.
- A new plan receives the next free number: `python .agents/skills/organize-plans/scripts/planos.py proximo`.
- Numbering is **single across both folders** and includes `## Descartados` in the queue. Discarded or discontinued numbers are **never reused**.

## 3. Implementation order: the queue

- The order lives in `.metadocs/implementation_plan/README.md`, in the table **"Fila de implementação"**. Every plan with status `proposto`, `aprovado`, or `em_execucao` appears there exactly once.
- Priority changed: reorder the table and record the reason in the column "Por que nesta posição". **Never rename** a plan to change its order.
- `ROADMAP.md` is a map, not an ordering file. Only the queue orders implementation.
- Ordering criteria, in this order: (1) technical dependency (what must exist first, including the delivery path to ship it); (2) open legal or security risk; (3) size, smaller deliveries first when the rest ties.

## 4. Status and folder

| `status` | Meaning | Folder |
| --- | --- | --- |
| `proposto` | Draft under review. | `implementation_plan/` |
| `aprovado` | Approved by the user; not started. | `implementation_plan/` |
| `em_execucao` | Code in progress. | `implementation_plan/` |
| `implementado` | Code and tests in the repository, gates green. | `implementation_plan/` while `pendencias` is not empty; `implemented/` when empty |
| `homologado` | Accepted in staging with evidence. | `implemented/` |
| `descontinuado` | Was implemented but stopped being valid (code deleted or replaced). Kept for traceability, with the reason at the top and `substituido_por` filled when a replacement exists. | `implemented/` |

Discarded plans (`descartado`) do not stay in any folder (`git rm` with reason in commit + entry in `## Descartados`). Moving between folders is always `git mv`, keeping the name.

## 5. Mandatory header

Every plan has the header defined in `.agents/rules/metadocs.md`. An old plan without a header receives one when renamed or changed.

## 6. Difficulty level (`nivel_de_dificuldade`)

Every plan in the queue has a qualitative difficulty level in three places: `nivel_de_dificuldade` in the YAML header (`facil`, `medio`, `dificil`, `extremo`), one short justification line below the title, and the matching label (`Fácil`, `Médio`, `Difícil`, `Extremo`) in the `Dificuldade` column of the queue.

| Level | Criteria |
| --- | --- |
| `facil` (`Fácil`) | Localized edit, text/UI tweak, documentation, or single-module fix with clear path. |
| `medio` (`Médio`) | New feature or refactor across multiple layers/tests with known patterns. |
| `dificil` (`Difícil`) | Complex business rules, cross-cutting schema/API changes, security/privacy, or open product decisions. |
| `extremo` (`Extremo`) | Infrastructure, live deployment, data migration with irreversible risk, or external hardware/network dependencies. |

## 7. Multi-stage plan: progress dashboard

A plan too large for a single delivery is divided into stages and stores its live status inside itself so any session or agent knows where work stopped without relying on chat memory:

- **Section `## Progresso`** near the top, containing:
  - **`### Onde paramos`:** line `Atualizado em AAAA-MM-DD: <situacao>`, `- **Situação do plano:**`, `- **Em andamento:**`, `- **Próximo passo exato:**`, `- **Bloqueios:**`, `- **Esperando resposta:**`.
  - **Table** with columns `Ordem`, `Etapa`, `Nome`, `Situação`, `Plano da etapa`, `Começou`, `Terminou`, `Prova`.
  - **`Ordem`:** sequential `1, 2, 3...` in row order, matching the dependency map table (`Depende de`). Stage numbers never change; priority changes update `Ordem` and row position.
  - **`Situação`:** closed list: `⬜ não iniciada`, `🔄 em execução`, `⏸️ pausada`, `⛔ bloqueada`, `✅ concluída`.
- **Section `## Diário de execução`** at the end: one entry per session, newest at the top, formatted as `- **AAAA-MM-DD** · Etapa N · o que foi feito, commits, o que ficou`. Old entries are never edited or deleted.
- If the project uses `decisoes.py` (`ASSUNTOS`), the dependency map table also includes the `Assuntos` column (1 to 3 subjects from `ASSUNTOS`).
- **Stage sub-plans:** a coding stage gets its own plan (`IP-NNNN_assunto.md`) referencing the multi-stage plan in `relacionados`, placed just above the parent plan in the queue.

# Execution Workflow

## Update "Onde paramos" and Diary at the end of a session

Always use the command (never edit `Onde paramos` or `Diário de execução` by hand):

```bash
python .agents/skills/organize-plans/scripts/planos.py onde-paramos \
  --situacao "a Parte 2 do IP-0012 está feita, sem commit." \
  --em-andamento "Etapa 3, [IP-0012](IP-0012_autenticacao.md): Parte 2 feita, sem commit." \
  --proximo-passo "a revisão do usuário e o commit da Parte 2; depois, a Parte 3." \
  --diario "Etapa 3, Parte 2 do [IP-0012](IP-0012_autenticacao.md) · resumo, commits e pendências."
```

Pass `--arquivo <caminho>` if there is more than one pending multi-stage plan. Use `--simular` to preview the unified diff before writing.

## Create a new plan

1. Run `planos.py proximo` for the number.
2. Pick the subject (rule 1) and create `IP-NNNN_assunto.md` in `.metadocs/implementation_plan/` with the header, `status: proposto`, and `nivel_de_dificuldade` (rule 6). The file is born **with the complete plan** written by `/plan`.
3. Insert the plan into the queue (rule 3), at the justified position, with `Dificuldade`.
4. Run `planos.py verificar`; it must print `ok`.

## Change priority

1. Reorder the queue table and update "Por que nesta posição".
2. No file is renamed.

## Discard a plan

1. Run `git rm` on the plan file in a dedicated commit whose message states **why** it was discarded and how to recover it (`git show <commit>^:<path>`).
2. Add `- IP-NNNN assunto: motivo. Removido no commit <hash>.` under `## Descartados` in `.metadocs/implementation_plan/README.md` so `planos.py proximo` never reuses the number.
3. Replace links to the discarded plan with plain text (`IP-NNNN (descartado)`).
4. Run `planos.py verificar`; it must print `ok`.

## Promote or discontinue

1. Update `status` and header dates.
2. If the folder changes (rule 4), `git mv` keeping the name.
3. Remove the plan from the queue if it left `proposto`, `aprovado`, or `em_execucao`.
4. If it is a stage sub-plan, update the stage row in the parent plan's `## Progresso` table with the new link in `implemented/`.
5. Fix links pointing to the old folder and run `planos.py verificar`.

## Rename (only to fix a non-compliant name)

1. `git mv` to the new name.
2. Search **all** references to the old name across the repository and update them to the new path.
3. `planos.py verificar` must print `ok`.

## Organize a batch (initial numbering or cleanup)

1. Run `planos.py inventario` to list each plan with its Git birth date, folder, and status.
2. **Implemented** plans receive numbers in chronological order of Git birth (never file modification time).
3. **Pending** plans receive the following numbers in queue order.
4. Check whether each implemented plan's code still exists; mark obsolete ones as `descontinuado`.
5. **Present the mapping table to the user** before renaming any file.
6. After approval: `git mv`, headers, links, queue, `planos.py verificar`, and project tests.

# Confirmation Gates

Stop and ask the user before:
- Renaming plans in batch (approved table required).
- Discarding a plan with `git rm`.
- Changing a plan's status to `homologado` (requires evidence listed in `evidencias`).
- Committing anything with impact or pushing, as defined in `.agents/rules/git.md` (section Authorization).

# Rules and Constraints

- **Never** rename to change priority; order lives in the queue.
- **Never** reuse a number.
- **Never** leave a discarded plan file on disk.
- **Never** rename in batch without the approved table.
- Run `planos.py verificar` before reporting any organization task as finished.

# Definition of Done

- [ ] `planos.py verificar` prints `ok`.
- [ ] The queue lists exactly the plans with status `proposto`, `aprovado`, or `em_execucao`, with difficulty and justification.
- [ ] No broken link to a plan remains.
- [ ] Any multi-stage plan has coherent `Progresso`, `Onde paramos`, dependency map, and `Diário de execução`.
- [ ] The report to the user, in `pt-BR`, lists what was changed.
