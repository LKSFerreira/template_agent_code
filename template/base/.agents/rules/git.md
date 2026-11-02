---
trigger: always_on
description: Version-control, commit, and pull-request rules.
---

# Git Rules

## Authorization

- **Criterion: the impact if the user does not review the change.** The user reviews through the modified files in the IDE; a commit takes the change out of that view.
  - **May commit without asking:** only what has no impact, such as a content correction approved in the conversation, outdated documentation, or a corrected plan.
  - **Leave uncommitted:** code, tests, scripts, Docker files, rules and skills (`.agents/`, `AGENTS.md`), ADRs, and any change that needs alignment, **even inside an approved plan**. The agent may suggest a checkpoint commit ("we closed several items, a commit from here would be good") and commits only with permission.
  - **When in doubt, treat the change as impactful.**
- Push, tag, and pull-request actions require an explicit user request.
- Never revert changes that may have been made by the user without clear approval.

## Commits

- Keep commits atomic: each commit MUST represent one logical objective.
- Do not use `git add .`, `git add -A`, or `git commit -a` when changes are heterogeneous.
- Commit messages MUST follow `.agents/skills/commit/`.
- Pull-request text MUST follow `.agents/skills/pr/`.
- Unless the user explicitly requests another language, write commit messages and pull-request text in Brazilian Portuguese (pt-BR). English in this file is instruction-only.
