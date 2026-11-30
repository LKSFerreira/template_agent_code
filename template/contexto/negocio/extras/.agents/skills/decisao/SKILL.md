---
name: decisao
alias: registra_decisao
description: Records a project decision (business, architecture, or operation) as one short DEC file in `.metadocs/decisoes/`, merges it with a valid decision on practically the same subject, replaces or discards an existing decision without editing it (moving it to `encerradas/`), and regenerates the index and per-subject pages. Use with /decisao, "registra essa decisão", "ficou decidido", "essa decisão mudou", "essa decisão caiu". Do not use for work still to be done (/plan), for a finished delivery (/feat), for an open debate, or for small reversible choices.
tags: [decisão, negócio, arquitetura, operação, metadocs, registro]
triggers: ["/decisao", "registra essa decisão", "ficou decidido", "documenta a decisão", "por que escolhemos", "essa decisão mudou", "essa decisão caiu"]
---

# Purpose

Turn a decision that was **already made** into a short, durable record, so that months later anyone understands **why** the project is the way it is, and the index shows at a glance what is valid today. Rules: `.agents/rules/decisoes.md`.

## Language Boundary (Mandatory)

Instructions in this file are in English solely for internal agent control. All user dialogue and every DEC file MUST be in Brazilian Portuguese (`pt-BR`), with paths relative to the repository root.

# When not to use

| Situation | Where it goes |
| --- | --- |
| The user is still discussing | A question in the plan, not a DEC |
| Work still to be done | `/plan` |
| A finished delivery | `/feat` and `HISTORY.md` |
| A small, reversible choice or a bug fix | The commit message |

# Execution Workflow

## A. New decision

1. **Pick the subjects first:** one to three from `ASSUNTOS` in `.agents/skills/decisao/scripts/decisoes.py`. Add a new subject to that list intentionally in the same change, never as free text.
2. **Read the page of each subject** (`.metadocs/decisoes/assuntos/<assunto>.md`, if it exists). If a valid decision already covers practically the same subject, do not create a sibling: go to workflow B and write one decision that merges both. Same domain with a different subject stays separate.
3. Run `python .agents/skills/decisao/scripts/decisoes.py proximo` for the number (it counts both folders).
4. Name `DEC-NNNN_assunto.md`: lowercase `snake_case`, no accents, up to 7 words describing the subject, no letter-and-number planning codes.
5. Copy `.agents/templates/decisao.md` and fill it from the conversation (do not interview the user). **One decision per file:** if the conversation decided three distinct things, create three files.
6. Set `tipo` (`negocio`, `arquitetura`, or `operacao`, one or more), `assuntos` (from step 1), `status: valendo`, and `decidido_por`.
7. Record only alternatives that were actually discussed; otherwise write `"Nenhuma alternativa foi discutida"`. Never invent alternatives, numbers, or evidence.
8. In the originating plan, replace the decision detail with a citation to `DEC-NNNN`.

## B. Decision changed, or merged with another on the same subject

1. Create a **new** DEC (workflow A) with `substitui: [DEC-NNNN, ...]`. Repeat everything that remains valid from the old ones so nobody needs to open them; state in Context what was merged or changed.
2. In each old one, change only `status: substituida` and `substituido_por: DEC-MMMM`. Never touch its body text.
3. Run `git mv` on each old file to `.metadocs/decisoes/encerradas/`, keeping the filename.

## C. Decision dropped

1. Change only `status: descartada`.
2. Append at the end a section `## Descarte` with the date and the reason.
3. Run `git mv` to `.metadocs/decisoes/encerradas/`.

## D. Always, at the end

1. Run `python .agents/skills/decisao/scripts/decisoes.py indice` to regenerate `.metadocs/decisoes/README.md` and `.metadocs/decisoes/assuntos/`.
2. Update links to any decision that moved to `encerradas/`. Live rules, skills, docs, and code must cite the decision valid today, not the replaced one (`decisoes.py citacoes trocar` helps automate this).
3. Run `python .agents/skills/decisao/scripts/decisoes.py verificar`; it must print `ok`.
4. Report the file path and a 2-line summary in `pt-BR`.

# Confirmation Gates

Ask the user before:
- Marking a decision as `substituida` or `descartada` when the user did not state that it changed or was dropped.
- Committing: DEC files have impact and stay uncommitted for review in the IDE (`.agents/rules/git.md`, section Authorization), unless the user asks to commit.

# Rules and Constraints

- **Never edit the text of a committed decision.** The guard test compares it with the commit that created it in Git, following the file into `encerradas/`. Only `status`, `substituido_por`, `assuntos`, and the final `## Descarte` may change.
- **Never edit the index or the subject pages by hand.**
- **Never leave a replaced or dropped decision outside `encerradas/`, nor a valid one inside it.**
- **Never create a DEC for an open debate.**
- When an undocumented decision appears during other work, mention it in one line at the end ("Isso parece uma decisão para registrar; quer que eu registre?") and continue.

# Definition of Done

- [ ] One file per decision, with a unique number, complete header, and one to three subjects from `ASSUNTOS`.
- [ ] No valid decision left on practically the same subject as the new one.
- [ ] Changed or dropped decisions linked or marked without editing their text, and moved to `encerradas/`.
- [ ] Index and subject pages regenerated, links updated, and `decisoes.py verificar` printing `ok`.
- [ ] The originating plan cites the `DEC-NNNN` number instead of holding the full decision.
