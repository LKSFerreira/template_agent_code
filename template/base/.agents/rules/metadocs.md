---
trigger: model_decision
description: Mandatory metadata header for documents in .metadocs/ and the lifecycle of implementation plans.
---

# Documentation Rules for `.metadocs/`

Control instructions are in English; documents written in `.metadocs/` are in Brazilian Portuguese (`pt-BR`).

## 1. Mandatory metadata header

Every new document in `.metadocs/` starts with a YAML block (front matter) before the content.

```yaml
---
titulo: Nome curto do documento
tipo: plano
status: proposto
nivel_de_dificuldade: medio
criado_em: AAAA-MM-DD
atualizado_em: AAAA-MM-DD
implementado_em: null
homologado_em: null
responsaveis: [Nome]
relacionados: []
evidencias: []
pendencias: []
substitui: []
substituido_por: null
---
```

- Dates use `AAAA-MM-DD`. A field without value is `null` or `[]`; it is never removed.
- Paths are relative to the repository root.
- `atualizado_em` changes on every relevant content change.
- Old documents receive the header when they are changed.
- `nivel_de_dificuldade` applies to plans (`facil`, `medio`, `dificil`, `extremo`); other document types may omit it.

## 2. Types

| `tipo` | Folder | Use |
| --- | --- | --- |
| `plano` | `implementation_plan/` or `implemented/` | What will be done and how. |
| `decisao` | `decisoes/` or `decisoes/encerradas/` | A decision already made (`DEC-NNNN`). Only in business projects, which ship the `decisoes` rule and `/decisao` skill. |

Other types (audit, runbook, meeting record) may be added as new folders when a project needs them; keep the same header.

## 3. Plan lifecycle

| `status` | Meaning | Folder |
| --- | --- | --- |
| `proposto` | Draft under review. | `implementation_plan/` |
| `aprovado` | Approved; not started. | `implementation_plan/` |
| `em_execucao` | Code in progress. | `implementation_plan/` |
| `implementado` | Code and tests in the repository, gates green. | `implementation_plan/` while `pendencias` is not empty; `implemented/` when empty |
| `homologado` | Accepted in staging with evidence. | `implemented/` |
| `descontinuado` | Implemented but no longer valid; kept for traceability with the reason at the top. | `implemented/` |

Discarded plans (`descartado`) do not stay in any folder: remove with `git rm` in a dedicated commit explaining why and record the number and reason under `## Descartados` in `.metadocs/implementation_plan/README.md` so the number is never reused.

Name, number, folder, difficulty, and queue of plans follow `.agents/skills/organize-plans/`: file `IP-NNNN_assunto.md`, a number that never changes, and implementation order in the queue of `implementation_plan/README.md`. `ROADMAP.md` is a map and does not order implementation.

**Promoting** a plan is moving the file to `implemented/` (`git mv`, keeping the name) when `pendencias` is empty, and fixing links that point to it. Never declare `homologado` without evidence listed in `evidencias`.
