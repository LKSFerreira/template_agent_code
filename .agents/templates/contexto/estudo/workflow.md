---
trigger: always_on
---

# Study Workflow

## Language Boundary (Mandatory)

- English in instruction files is solely the internal instruction language. It MUST NOT change the project's output language.
- Unless the user explicitly requests another language, agents MUST produce all natural-language output in Brazilian Portuguese (pt-BR), including responses, plans, summaries, documentation, code comments, error messages, and user-facing text.
- Preserve UTF-8 encoding and correct Portuguese diacritics in every pt-BR text.

## Principles

- Explain relevant technical decisions and trade-offs.
- Prioritize small, verifiable, and isolated examples.
- Document learnings in `.metadocs/` as the study evolves.
- Maintain clean organization and readability even in experimental code.

## Steps

1. **Discovery:** understand the goal, stack, and current progress of the study.
2. **Plan:** outline the next practical experiment or lesson step.
3. **Execution:** implement in small, testable increments.
4. **Verification:** run checks, tests, or examples that validate the concept.
5. **Record:** update roadmaps, history, or walkthrough documents as appropriate.

## Didactics and Code Comments

Code comments must explain non-obvious decisions and concepts. Avoid line-by-line restatements when expressive naming is sufficient.
