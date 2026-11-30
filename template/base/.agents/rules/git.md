---
trigger: always_on
description: Version-control, commit, and pull-request rules.
---

# Git Rules

## Authorization

- **Criterion: the impact if the user does not review the change.** The user reviews through the modified files in the IDE; a commit takes the change out of that view.
  - **May commit without asking:** only what has no impact, such as a content correction approved in the conversation, outdated documentation, or a corrected plan.
  - **Leave uncommitted:** code, tests, scripts, Docker files, rules and skills (`.agents/`, `AGENTS.md`), decisions (`DEC`), and any change that needs alignment, **even inside an approved plan**. The agent may suggest a checkpoint commit ("we closed several items, a commit from here would be good") and commits only with permission.
  - **Unapproved proposals stay uncommitted:** agent proposals that the user has not explicitly approved stay out of commits, even in documents.
  - **Ordering sentences do not authorize commits:** a phrase describing work order ("test and commit before step 5") is not permission to commit. When in doubt, ask.
- **Clean working tree before starting a plan:** once a plan is approved, check `git status`; if pending changes exist, propose committing first. If the user chooses to start anyway, warn about the risks (mixed changes, no clean rollback point).
- Push, tag, and pull-request actions require an explicit user request.
- Never revert changes that may have been made by the user without clear approval.

## Branching and integration (trunk-based)

- `main` is the integration branch and is always tested. A `git push` to `main` never deploys on its own.
- Every change starts in a short-lived branch from `main`, named `type/short-description` (`feat/`, `fix/`, `refactor/`, `docs/`, `chore/`, `test/`), without a person's name.
- Nothing enters `main` without the local gates green: lint and the full test suite. Exception: a branch whose `git diff --name-only main` contains **only** `.md` files skips the test suite.
- If the project installs a `pre-commit` or `pre-push` hook that runs the gates, never bypass it (`--no-verify`) without explicit user request.
- Integrate with `git rebase main` followed by `git merge --ff-only`, keeping a linear history. Delete the branch after integrating.
- To undo a delivery, revert on `main` with a new commit; never rewrite the shared history.
- Projects that deploy through environment branches (for example, `homologacao` and `producao`) record that flow in a decision (`DEC`) and in this file, and let those branches receive only fast-forward merges from the previous stage.

## Commits

- Keep commits atomic: each commit MUST represent one logical objective.
- **No co-authorship trailers:** commits and Pull Requests MUST NEVER include `Co-Authored-By`, "Generated with ...", or any equivalent AI attribution line. The message ends at the body.
- Do not use `git add .`, `git add -A`, or `git commit -a` when changes are heterogeneous.
- Commit messages MUST follow `.agents/skills/commit/`.
- Pull-request text MUST follow `.agents/skills/pr/`.
- Unless the user explicitly requests another language, write commit messages and pull-request text in Brazilian Portuguese (pt-BR). English in this file is instruction-only.
