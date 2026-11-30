---
name: feat
alias: fecha_feature
description: Finalizes a feature documentation lifecycle, promoting implementation plans from '.metadocs/implementation_plan/' to '.metadocs/implemented/' and synchronizing history, multi-stage dashboards, and roadmaps.
tags: [feature, delivery, documentation, promotion, completion, release]
triggers: ["/feat", "finaliza a feature", "feature pronta", "entrega", "fecha feature", "concluído"]
---

# Purpose

Use this skill whenever a feature or planned delivery is completed (triggered via `/feat` or phrases like "finaliza a feature"). It orchestrates the documentation promotion lifecycle, moving plans into finalized implementation records and updating project tracking files.

## Language Boundary (Mandatory)

Instructions in this file are in English solely for internal agent control. All documentation files (`.metadocs/`, `HISTORY.md`, `ROADMAP.md`), user dialogue, summaries, and code comments MUST remain strictly in Brazilian Portuguese (`pt-BR`).

# Prerequisites

1. Verify whether a corresponding plan exists in `.metadocs/implementation_plan/IP-NNNN_<subject>.md`.
2. Confirm the code implementation has been tested and verified without loose ends (and no unaddressed `pendencias` remain if moving to `implemented/`).

# Execution Workflow

Select the appropriate flow based on prior documentation state:

## Flow A: Promoting an Existing Implementation Plan
1. **Synchronize Details:** Update `.metadocs/implementation_plan/IP-NNNN_<subject>.md` updating `status` (`implementado` or `homologado`), `atualizado_em`, `implementado_em`, and recording final verification results.
2. **Promote Artifact:** Follow `.agents/skills/organize-plans/` (section "Promote or discontinue"): `git mv` to `.metadocs/implemented/` **keeping the `IP-NNNN_...` name** (only if `pendencias` is empty), remove the plan from the queue, update any parent multi-stage plan's `## Progresso` table (if this was a stage sub-plan), fix broken links, and run `python .agents/skills/organize-plans/scripts/planos.py verificar` (`ok`).
3. **Update History and Roadmap:**
   - Add a chronological entry with a relative markdown link to `HISTORY.md`.
   - Update `ROADMAP.md` marking the corresponding task as completed (`[x]`).

## Flow B: Ad-hoc Delivery Documentation (No prior plan)
1. **Create Record:** Get the next number from `.agents/skills/organize-plans/` (`planos.py proximo`) and create `IP-NNNN_<subject>.md` directly in `.metadocs/implemented/`, with the header from `.agents/rules/metadocs.md` and `status: implementado`.
2. **Document Implementation:** Detail the context of the change, architectural adjustments made, and validation steps.
3. **Update History and Verify:** Add the entry into `HISTORY.md` linking relatively to the new `.metadocs/implemented/IP-NNNN_<subject>.md`, update `ROADMAP.md` if applicable, and run `planos.py verificar`.

# Rules and Constraints (Guardrails)

- **No Duplicate Artifacts:** NEVER leave duplicate copies in both `implementation_plan/` and `implemented/`. Moving via `git mv` is mandatory.
- **File Naming:** `IP-NNNN_<subject>.md` in lowercase `snake_case`, as defined by `organize-plans`.
- **Relative Links Only:** NEVER use absolute OS paths (such as `file:///` or `C:\`) in `HISTORY.md`, `ROADMAP.md`, or `.metadocs/`. Always use relative markdown links.
- **Language:** All written content inside `.metadocs/`, `HISTORY.md`, and `ROADMAP.md` must be in `pt-BR`, without em-dashes.
