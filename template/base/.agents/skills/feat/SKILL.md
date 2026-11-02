---
name: feat
alias: fecha_feature
description: Finalizes a feature documentation lifecycle, promoting implementation plans from '.metadocs/implementation_plan/' to '.metadocs/implemented/' and synchronizing history and roadmaps.
tags: [feature, delivery, documentation, promotion, completion, release]
triggers: ["finaliza a feature", "feature pronta", "entrega", "fecha feature", "concluído"]
---

# Purpose

Use this skill whenever a feature or technical task is completed (triggered via `/feat` or phrases like "finaliza a feature"). It orchestrates the documentation promotion lifecycle, moving plans into finalized implementation records and updating project tracking files.

## Language Boundary (Mandatory)

Instructions in this file are in English solely for internal agent control. All documentation files (`.metadocs/`, `HISTORY.md`, `ROADMAP.md`), user dialogue, summaries, and code comments MUST remain strictly in Brazilian Portuguese (`pt-BR`).

# Prerequisites

1. Verify whether a corresponding plan exists in `.metadocs/implementation_plan/IP-NNNN_<subject>.md`.
2. Confirm the code implementation has been tested and verified without loose ends.

# Execution Workflow

Select the appropriate flow based on prior documentation state:

## Flow A: Promoting an Existing Implementation Plan
1. **Synchronize Details:** Update `.metadocs/implementation_plan/IP-NNNN_<subject>.md` converting future-tense plans to past-tense descriptions of actual implementations, architectural decisions, and verification results.
2. **Promote Artifact:** follow `.agents/skills/organize-plans/` (section "Promote, discontinue, or discard"): update `status`, `git mv` to `.metadocs/implemented/` **keeping the `IP-NNNN_...` name**, remove the plan from the queue, and run `planos.py verificar`.
3. **Update History and Roadmap:**
   - Add a chronological entry with relative markdown link to `HISTORY.md`.
   - Update `ROADMAP.md` marking the corresponding task as completed (`[x]`).

## Flow B: Ad-hoc Delivery Documentation (No prior plan)
1. **Create Record:** get the next number from `.agents/skills/organize-plans/` and create `IP-NNNN_<subject>.md` directly in `.metadocs/implemented/`, with the header from `.agents/rules/metadocs.md`.
2. **Document Implementation:** Detail the context of the change, architectural adjustments made, and validation steps.
3. **Update History:** Add the entry into `HISTORY.md` linking relatively to the new `.metadocs/implemented/IP-NNNN_<subject>.md`.

# Rules and Constraints (Guardrails)

- **No Duplicate Artifacts:** NEVER leave duplicate copies in both `implementation_plan/` and `implemented/`. Moving/promoting is mandatory.
- **File Naming:** `IP-NNNN_<subject>.md`, up to 3 subject words in lowercase `snake_case`, as defined by `organize-plans` (e.g., `IP-0007_autenticacao_jwt.md`).
- **Relative Links Only:** NEVER use absolute OS paths (such as `file:///` or `C:\`) in `HISTORY.md` or `ROADMAP.md`. Always use relative markdown links (e.g., `[.metadocs/implemented/<plan>.md](.metadocs/implemented/<plan>.md)`).
- **Language:** All written content inside `.metadocs/`, `HISTORY.md`, and `ROADMAP.md` must be in `pt-BR`.
