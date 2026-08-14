---
trigger: always_on
---

# Required Workflow

## Language Boundary (Mandatory)

- English in instruction files is solely the internal instruction language. It MUST NOT change the project's output language.
- Unless the user explicitly requests another language, agents MUST produce all natural-language output in Brazilian Portuguese (pt-BR), including responses, plans, summaries, documentation, code comments, error messages, and user-facing text.
- Preserve UTF-8 encoding and correct Portuguese diacritics in every pt-BR text.

## Principles

- Understand the context before changing files.
- Prefer small, verifiable changes that follow repository rules.
- Use skills in `.agents/skills/` when the task matches an existing automation.
- Do not commit, push, or open a pull request without an explicit request.
- Do not simulate execution: when validation is needed, run the real command or state that it could not be run.

## Steps

1. **Discovery:** read the rules, documentation, and affected files.
2. **Plan:** define the minimum necessary change and its risks.
3. **Execution:** implement only the requested scope.
4. **Validation:** run tests, checks, or static analysis compatible with the project.
5. **Summary:** report what changed, how it was validated, and any limitations.

## Safety Gate

Stop and align with the user when:

- the change could delete data or overwrite external work;
- product ambiguity could change the solution;
- validation requires unavailable credentials, external services, or permissions.
