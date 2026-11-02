---
name: adr
alias: registra_decisao
description: Architecture Decision Record - Records an architecture or business decision as an ADR in `.metadocs/architecture_decision_record/`, filling context, decision, alternatives, and consequences from the conversation. Use with /adr, "registra essa decisão", "cria um ADR", "documenta por que escolhemos". Do not use for a plan of work to be done (/plan), for a finished delivery (/feat), or for small reversible choices.
tags: [adr, decisão, arquitetura, negócio, metadocs, registro]
triggers: ["/adr", "registra essa decisão", "cria um ADR", "documenta a decisão", "por que escolhemos", "ficou decidido", "decision record"]
---

# Purpose

Turn a decision that was **already made** into a durable record, so that months later anyone understands **why** the project is the way it is. The ADR documents; it never gates the work. Do not delay implementation waiting for an ADR: the decision can be recorded right after it is made.

**Use when:** the user states or confirms a decision with real alternatives and lasting consequence (database, architecture, stack, authentication, pricing, API standard, dropping a technology), or asks to register one.

**Do not use when:**

| Situation | Where it goes |
|:---|:---|
| Work still to be done, with steps and tests | `/plan` |
| A finished delivery | `/feat` and `HISTORY.md` |
| A small, reversible choice or a bug fix | Commit message or the plan |
| A decision that is still being discussed and the user wants to keep talking | Conversation first; record it as `proposta` only if asked |

If the choice does not seem to deserve an ADR, say so in **one line** and suggest where it fits better. If the user still wants the ADR, create it without argument.

## Language Boundary (Mandatory)

Instructions in this file are in English solely for internal agent control. All user dialogue and the ADR itself MUST remain strictly in Brazilian Portuguese (`pt-BR`), with paths relative to the repository root.

# Prerequisites

- The folder `.metadocs/architecture_decision_record/` and the model `ADR-0000_modelo.md` (create the folder if missing).
- Rules in `.agents/rules/adr.md` and the header in `.agents/rules/metadocs.md`.

# Execution Workflow

## 1. Gather from the conversation

Fill the ADR from what was already said: context, decision, alternatives, consequences. **Do not interview the user.**

- If something essential is missing, ask **once**, with at most 3 short questions in a single message.
- If the user does not answer, write the ADR anyway and list the gap in `pendencias` (for example, "Confirmar alternativa X descartada"). Never block on a missing answer.
- Record **only alternatives that were actually considered**. If none were discussed, write "Nenhuma alternativa foi discutida" and add it to `pendencias`. Never invent alternatives.
- Do not run measurements or experiments to fill "O que foi medido". Record evidence that exists; otherwise write "Sem medição" and say what the decision is based on.

## 2. Number and name

1. List `.metadocs/architecture_decision_record/`; the number is the highest `ADR-NNNN` found (ignoring `ADR-0000_modelo.md`) plus one, with four digits. Numbers are never reused.
2. Name: `ADR-NNNN_assunto.md`, lowercase `snake_case`, without accents, up to 7 words (connectives do not count), saying the subject of the decision. No letter-and-number planning codes.

## 3. Write the ADR

1. Copy the structure of `ADR-0000_modelo.md` and fill every section with real content; remove the model's guidance text.
2. Header: `tipo: decisao`; `status: vigente` when the decision is made, or `proposta` when the user said it is not final; `decidido_por` is the user's name (from the conversation or `git config user.name`; ask only if neither exists); `criado_em` and `atualizado_em` with today's date.
3. Use a table in "Decisão" with ids D1, D2... when there is more than one decision.
4. "Quando revisitar" must be an objective condition (a volume, a date, a change of provider), not "quando necessário".

## 4. When the decision replaces another

1. Fill `substitui` in the new ADR.
2. In the old ADR, set `status: substituida`, fill `substituido_por`, and update `atualizado_em`. Do not rewrite its body.
3. A decision that contradicts a `vigente` ADR without the user saying it replaces it: ask in one line whether it replaces ADR-NNNN.

## 5. Link and report

1. Add the ADR in `relacionados` of the related plan, and, if the decision came from a plan that exists, point the plan's "Decisões de desenho" section to the ADR.
2. Add an entry in `HISTORY.md` only when the decision came with a delivery; a decision alone does not need one.
3. Tell the user the **path** and a 3-line summary, and ask them to point out anything wrong. The user can correct the ADR directly; there is no approval step.

# Confirmation Gates

Ask the user before:
- Marking an existing `vigente` ADR as `substituida` when the user did not say the new decision replaces it.
- Changing the substance of an ADR already decided (create a new one that replaces it instead). Fixing typos and broken links does not need confirmation.
- Committing or pushing. ADRs have impact: they stay uncommitted until the user asks or allows (`.agents/rules/git.md`, section Authorization).

Nothing else blocks: no approval before writing, no review round, no mandatory fields the user must supply.

# Rules and Constraints

- **Do:** record the *why* and the discarded alternatives, not only the result; keep it short (a clear ADR fits in one screen of text); cite real files and evidence.
- **Do not:** invent alternatives, evidence, numbers, or decision-makers; leave placeholder text; rewrite a decided ADR; create ADRs for trivial choices on your own initiative; stop other work waiting for the ADR.
- When you notice an undocumented decision during other work, mention it in one line at the end ("Isso parece uma decisão para registrar em ADR; quer que eu registre?") and continue.

# Definition of Done

- [ ] The file `ADR-NNNN_assunto.md` exists with a unique number, a complete header, and all sections filled.
- [ ] Alternatives and evidence are real or explicitly marked as absent; gaps are in `pendencias`.
- [ ] If it replaces another ADR, both are linked and the old one has `status: substituida`.
- [ ] No `{{...}}` or model guidance text remains.
- [ ] The user received the path and the summary, in `pt-BR`.
