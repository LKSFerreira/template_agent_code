---
name: organize-plans
alias: organiza_planos
description: Numbers, names, orders, and moves implementation plans in `.metadocs/` with the `IP-NNNN_` prefix, maintains the implementation queue, and verifies the rules. Use whenever a plan is created, its priority changes, it is promoted to `implemented/`, discontinued, or when asked to organize plans. Do not use to write the plan content (that is `/plan`) or to close a delivery (that is `/feat`).
tags: [plano, numeração, metadocs, fila, organização, nomes, prioridade]
triggers: ["/organizar-planos", "organiza os planos", "numera o plano", "cria o plano", "novo plano", "muda a prioridade", "fila de implementação", "descontinua o plano"]
---

# Purpose

Keep implementation plans organized without relying on conversation memory. This skill owns the **name**, **number**, **status**, **folder**, and **queue position** of every plan in `.metadocs/implementation_plan/` and `.metadocs/implemented/`. The plan content is written by `/plan`; the closing of a delivery is done by `/feat`. Both call this skill for name, number, and queue.

**Use when:** creating a plan, changing priority, promoting/discontinuing/discarding a plan, renaming a plan with a wrong name, or organizing a batch of plans.

**Do not use when:** writing the plan body (`/plan`) or documenting a finished feature (`/feat`).

## Language Boundary (Mandatory)

Instructions in this file are in English solely for internal agent control. All user dialogue, plan content, queue text, and reports MUST remain strictly in Brazilian Portuguese (`pt-BR`).

# Prerequisites

- A Git repository with `.metadocs/implementation_plan/` and `.metadocs/implemented/`. Create the folders and the queue file (`implementation_plan/README.md`) if they do not exist.
- Python 3.10 or newer and Git in the `PATH` (the script uses only the standard library). On systems where the command is `python3`, use it in place of `python`.
- Header rules in `.agents/rules/metadocs.md`.

# Rules

## 1. Name: `IP-NNNN_assunto.md`

- `IP` = implementation plan. `NNNN` = four-digit number.
- `assunto`: up to **3 words** in lowercase `snake_case`, without accents, saying **what the plan is about**. Connectives (`de`, `e`, `da`, `para`...) do not count. Example: `IP-0047_sistema_unico_postgresql.md`.
- **Forbidden:** letter-and-number planning codes in the subject (`h2`, `pr3`, `s1`, `v1`...). The name says the subject, not the stage of an old plan.
- No vague names (`ajustes`, `melhorias`, `tudo`): the name must make clear what the plan does.

## 2. Number: identity, never priority

- The number is born with the plan and **never changes**. Changing priority, status, or folder does not rename the file.
- A new plan receives the next free number: `python .agents/skills/organize-plans/scripts/planos.py proximo`.
- Numbering is **single across both folders**. The number of a discarded or discontinued plan is **never reused**.

## 3. Implementation order: the queue

- The order lives in `.metadocs/implementation_plan/README.md`, in the table **"Fila de implementação"**. Every plan with status `proposto`, `aprovado`, or `em_execucao` appears there exactly once.
- Priority changed: reorder the table and record the reason in the column "Por que nesta posição". **Never rename** a plan to change its order.
- `ROADMAP.md` is a map, not an ordering file. Only the queue orders implementation.
- Ordering criteria, in this order: (1) technical dependency (what must exist first, including the delivery path to ship it); (2) open legal or security risk; (3) size, smaller deliveries first when the rest ties. Business deadlines do not reorder the queue.

## 4. Status and folder

| `status` | Meaning | Folder |
| --- | --- | --- |
| `proposto` | Draft under review. | `implementation_plan/` |
| `aprovado` | Approved by the user; not started. | `implementation_plan/` |
| `em_execucao` | Code in progress. | `implementation_plan/` |
| `implementado` | Code and tests in the repository, gates green. | `implementation_plan/` while `pendencias` is not empty; `implemented/` when empty |
| `homologado` | Accepted in staging with evidence. | `implemented/` |
| `descontinuado` | Was implemented but stopped being valid (code deleted or replaced). Kept for traceability, with the reason at the top and `substituido_por` filled when a replacement exists. | `implemented/` |
| `descartado` | Will never be executed; the reason stays in the text. | `implementation_plan/` |

Moving between folders is always `git mv`, keeping the name.

## 5. Mandatory header

Every plan has the header defined in `.agents/rules/metadocs.md`. An old plan without a header receives one when renamed or changed.

# Execution Workflow

## Create a new plan

1. Run `planos.py proximo` for the number.
2. Pick the subject (rule 1) and create `IP-NNNN_assunto.md` in `.metadocs/implementation_plan/` with the header and `status: proposto`. The file is born **with the complete plan** written by `/plan`; never with scope only.
3. Insert the plan into the queue (rule 3), at the justified position.
4. `planos.py verificar` must print `ok`.

## Change priority

1. Reorder the queue table and update "Por que nesta posição".
2. No file is renamed.

## Promote, discontinue, or discard

1. Update `status` and the header dates.
2. If the folder changes (rule 4), `git mv` keeping the name.
3. Remove the plan from the queue if it left `proposto`, `aprovado`, or `em_execucao`.
4. Fix links pointing to the old folder and run `planos.py verificar`.

## Rename (only to fix a non-compliant name)

1. `git mv` to the new name.
2. Search **all** references to the old name in the repository (`.md`, source, scripts, config), outside `.git/` and dependency folders, and replace them with the new path.
3. `planos.py verificar` must print `ok`; it reports any broken link to `implementation_plan/` or `implemented/`.

## Organize a batch (initial numbering or cleanup)

1. `planos.py inventario` lists each plan with its Git birth date, folder, and status.
2. **Implemented** plans (`implementado`, `homologado`, `descontinuado`, even those still in `implementation_plan/`) receive numbers in chronological order of Git birth. File modification time is **never** used.
3. **Pending** plans (`proposto`, `aprovado`, `em_execucao`) receive the following numbers, in queue order (rule 3).
4. For each implemented plan, check whether what it delivered still exists in the code. If it was deleted or replaced, the status becomes `descontinuado`, with one line at the top saying why.
5. **Present the table to the user** (number, current name, new name, status, date used, reason for each discontinued plan, order of pending plans) **before** renaming any file.
6. After approval: `git mv`, headers, links, queue, `planos.py verificar`, and the project's validation.

# Confirmation Gates

Stop and ask the user before:
- Renaming plans in batch (the approved table is required).
- Changing a plan's status to `homologado` (requires evidence listed in `evidencias`).
- Deleting a plan. Plans are never deleted: what stopped being valid becomes `descontinuado` or `descartado`.
- Committing or pushing. Version control follows `.agents/rules/git.md` and happens only on explicit request.

# Rules and Constraints

- **Never** rename to change priority; order lives in the queue.
- **Never** reuse a number.
- **Never** delete a plan.
- **Never** rename in batch without the approved table.
- Run `planos.py verificar` before reporting any organization task as finished.

# Definition of Done

- [ ] `planos.py verificar` prints `ok`.
- [ ] The queue lists exactly the plans with status `proposto`, `aprovado`, or `em_execucao`, with a reason for each position.
- [ ] No broken link to a plan remains.
- [ ] The report to the user, in `pt-BR`, lists what was renamed, moved, or reordered.
