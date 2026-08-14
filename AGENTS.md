# LKSFerreira Template Repository

This repository contains the multi-agent template used to initialize **projects** and **studies**.

> LINGUAGEM_PROJETO: template

## Universal Agent Architecture

This template generates projects compatible with **any LLM agent**, regardless of platform:

| File | Target platform |
|---|---|
| `AGENTS.md` | GitHub Copilot CLI, OpenAI Codex, and generic agents |
| `CLAUDE.md` | Claude Code (Anthropic) |
| `GEMINI.md` | Gemini / Antigravity IDE |
| `.github/copilot-instructions.md` | GitHub Copilot (editor) |

All adapters point to the same source of truth: `.agents/`.

## Mandatory Language Contract

Read `.agents/rules/language.md` before acting. All internal control instructions are written in English, but **all natural-language output and project-authored content must remain Brazilian Portuguese (`pt-BR`)**. Never translate project content into English unless the user explicitly asks.

## Source of Truth

- Rules: `.agents/rules/`
- Skills: `.agents/skills/`
- Templates: `.agents/templates/`
- Contexts: `.agents/templates/contexto/`
- Meta-documentation: `.metadocs/`

## Usage

To initialize a new environment from this template, run:

```bash
./init.sh
```

The script asks which context to apply and configures:

- `AGENTS.md`, `CLAUDE.md`, and `GEMINI.md` (universal adapters)
- `.github/copilot-instructions.md` (GitHub Copilot editor adapter)
- `README.md` and `.agents/rules/workflow.md` (context)
- Docker structure (optional)

## Contexts

- Project: `.agents/templates/contexto/projeto/`
- Study: `.agents/templates/contexto/estudo/`

All other rules, skills, and templates are shared between contexts.

## Version Control Rule

Run commits, pushes, and Pull Requests only when the user explicitly requests them.
