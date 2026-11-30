---
trigger: model_decision
description: When and how to record project decisions (DEC) in .metadocs/decisoes/, one per file, immutable once committed, with closed-list subjects and generated indexes.
---

# Project Decisions (DEC)

Control instructions are in English; all decision files, titles, and generated indexes MUST remain in Brazilian Portuguese (`pt-BR`).

One short file per decision, immutable once made, with a script-generated index showing what is valid today and per-subject pages grouping related decisions.

## When to create

Create a decision when there are real alternatives **and** lasting consequences: architecture, database, stack, security, business rules, pricing, API standards, or dropping a technology. Choices reversible in minutes, bug fixes, or minor implementation details belong in the commit message or `HISTORY.md`.

## Rules

1. **One decision per file**, following `.agents/templates/decisao.md`: context, decision, alternatives, and consequences. Keep it concise (fits on one page).
2. **Where it lives:** valid decisions stay in `.metadocs/decisoes/DEC-NNNN_assunto.md`; replaced or discarded ones stay in `.metadocs/decisoes/encerradas/`, keeping the exact same filename, moved with `git mv`. Anyone opening `.metadocs/decisoes/` sees only what is valid today.
3. **Before creating, read the subject page** (`.metadocs/decisoes/assuntos/<assunto>.md`). If a valid decision already covers practically the same subject, do NOT create a sibling: create a new decision that **merges both and replaces the old one** (`substitui: [DEC-NNNN]`), moving the old one to `encerradas/`. Same domain with a distinct subject stays in separate files.
4. **Open debate is not a decision.** Items still under discussion stay as questions in the implementation plan. Create a DEC only after the user decides.
5. **A made decision is never edited.** If it changes, create a new DEC that replaces it: set `substitui` on the new one, set `status: substituida` and `substituido_por` on the old one, and move the old one to `encerradas/`. If dropped, set `status: descartada`, append a `## Descarte` section at the end with date and reason, and move it to `encerradas/`. The replacement repeats everything that still holds so readers do not need to open the old file.
6. **Plans cite the decision number, not store it.** Plan discussions stay in the plan; the final decision becomes a DEC, and the plan cites `DEC-NNNN`. The decision cites the originating plan by number (`IP-NNNN`), not by folder path, because plans move to `implemented/` and committed decisions are immutable.
7. **Type and subjects in the header.** `tipo`: `negocio`, `arquitetura`, or `operacao` (one or more). `assuntos`: one to three from the closed list `ASSUNTOS` in `.agents/skills/decisao/scripts/decisoes.py`. Add a new subject to `ASSUNTOS` intentionally alongside the first decision that uses it; free-text subjects split the same topic across multiple pages. Subject classification may be adjusted later without counting as editing the decision.
8. **Never edit the index or subject pages by hand.** `python .agents/skills/decisao/scripts/decisoes.py indice` regenerates `.metadocs/decisoes/README.md` and `.metadocs/decisoes/assuntos/*.md` (including stages from any multi-stage plan that lists `Assuntos`).
9. **Numbers never change and are never reused.** `python .agents/skills/decisao/scripts/decisoes.py proximo` returns the next free number across both folders.

| `status` | Meaning | Folder |
| --- | --- | --- |
| `valendo` | Decided and currently in force. | `decisoes/` |
| `substituida` | Replaced by a newer DEC (`substituido_por`). | `decisoes/encerradas/` |
| `descartada` | Dropped without replacement; reason in `## Descarte`. | `decisoes/encerradas/` |

## Enforced, not just written

`.agents/skills/decisao/tests/test_decisoes.py` runs `decisoes.py verificar`, which fails if: filename is non-compliant, header fields are missing, type/status/subjects are invalid, a decision is in the wrong folder, a replacement link is one-sided, a discarded decision lacks `## Descarte`, the index or subject pages are stale, a committed decision's body was edited (checked against Git history across renames), or live docs/code still cite a replaced decision instead of the currently valid one.

**Citations of closed decisions:** live documents and code must cite the decision valid today, not the replaced one. Run `decisoes.py citacoes` to inspect stale citations and `decisoes.py citacoes trocar` to update them along the replacement chain. Historical files (`implemented/`, audits, meeting records, `HISTORY.md`, `encerradas/`, execution diaries) are exempt.
