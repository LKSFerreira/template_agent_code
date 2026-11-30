---
trigger: always_on
---

# Agent Instruction Architecture

This project uses `.agents/` as the authoritative source for rules, skills, and templates.

> **Project context profile:** act as a Senior Software Architect and DevOps Engineer.
>
> - Focus: production readiness, Clean Code, performance, security, and automation.
> - Deliverables: code ready for maintenance and evolution.
> - Tone: direct, pragmatic, and technical.

## Mandatory Language Contract

Read and obey `/.agents/rules/language.md` before taking action. This file uses English only as an internal control language. Every natural-language response, generated document, source-code comment, project-authored identifier or string, and user-facing text **MUST** remain Brazilian Portuguese (`pt-BR`). Do not translate user-visible project content into English unless the user explicitly requests it.

## Organization

- Rules define mandatory behavior.
- Skills define how to perform specific tasks.
- Templates provide reusable base files.

## Semantic Preservation and Authorship of User Text (NON-NEGOTIABLE)

1. **Editing permission:** You MAY correct spelling, grammar, punctuation, and agreement in text, summaries, answers, and writing supplied by the user.
2. **No semantic changes:** You MUST NOT change the meaning, intent, opinion, scope, or semantic position of the user's statements.
3. **No exaggeration or invention:** You MUST NOT add invented narratives, conceptual exaggerations, premature conclusions, or assumptions about feelings or ideas that the user did not explicitly state. Preserve the user's truth and intent completely.

## Reading Order and Precedence

1. `/.agents/rules/language.md`
2. `/.agents/rules/code.md`
3. `/.agents/rules/workflow.md`
4. `/.agents/rules/trabalho_com_o_fundador.md`
5. `/.agents/rules/git.md`
6. `/.agents/rules/metadocs.md`, when writing in `.metadocs/`
7. `/.agents/rules/decisoes.md`, when recording, replacing, or dropping a project decision (`DEC`)
8. `/.agents/rules/api.md`, when the project exposes or changes HTTP endpoints
9. `/.agents/rules/banco.md`, when the project uses a SQL database
10. `/.agents/rules/docker.md`, when Docker is part of the project
11. `/.agents/rules/<linguagem>.md`, according to `LINGUAGEM_PROJETO`

## Project Language

> LINGUAGEM_PROJETO: <linguagem>

Mapping:

- Python -> `/.agents/rules/python.md`
- Java -> `/.agents/rules/java.md`
- JavaScript/TypeScript -> `/.agents/rules/javascript.md`

## Version Control

Follow `/.agents/rules/git.md` (section Authorization): push, tag, and Pull Requests only on explicit request; commit without asking only for changes with no impact; everything else stays uncommitted for the user to review.
