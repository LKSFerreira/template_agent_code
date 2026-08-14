# Plano: Skill `graphify` (instalação + uso em todos os projetos)

## Contexto

O usuário usa múltiplos harnesses/LLMs (Claude Code, Codex, Kilo Code, GitHub Copilot CLI, Google Antigravity) e quer o `graphify` disponível em **todos** os projetos. A skill deve:

1. Ser acionável sozinha (`/graphify`) **ou** junto com a skill `init`.
2. Instalar o CLI `graphify` sob demanda (lazy-install) se ausente.
3. Registrar o graphify nas **5 plataformas** em todo projeto, de forma **project-scoped** (`--project`, committável).
4. Gerar o grafo inicial (`graphify .`) ao final.

Decisões confirmadas com o usuário:
- **Plataformas:** sempre as 5 listadas (claude, codex, kilo, copilot, antigravity).
- **Escopo:** `--project` (arquivos no repo, versionáveis).
- **CLI ausente:** usar `uv`; se `uv` não existir, instalar `uv` primeiro (winget no Windows / curl installer em Unix).
- **Build:** gerar `graphify .` automaticamente após registrar.

A skill entra em `.agents/skills/graphify/` deste template, então propaga para todos os projetos novos criados via `init`.

## Entregáveis

### 1. `.agents/skills/graphify/SKILL.md` (obrigatório)

Frontmatter (padrão `create-skill`):

```yaml
---
name: graphify
alias: mapear_grafo
description: Instala e registra o graphify (knowledge graph local do projeto) em todas as harnesses e gera o grafo inicial. Use ao pedir para "mapear o projeto", "usar graphify", ou junto com a skill init.
tags: [graphify, knowledge-graph, mapeamento, install, projeto, contexto]
triggers: ["usa o graphify", "instala o graphify", "mapeia o projeto", "knowledge graph", "graphify", "gera o grafo"]
---
```

Conteúdo (pt-BR, seguindo `Propósito` / `Pré-requisitos` / `Instruções de Execução` / `Regras e Restrições`):

- **Guard de instalação (lazy-install):** primeiro comando é `graphify --version`. Se falhar (command not found), executar a instalação do CLI (etapa abaixo). Isso satisfaz "se tentar usar e não tiver instalado, inicia a instalação".
- **Instalar uv se ausente:** `uv --version`; se faltar → Windows: `winget install astral-sh.uv`; Unix: `curl -LsSf https://astral.sh/uv/install.sh | sh`; depois `uv tool update-shell`.
- **Instalar CLI:** `uv tool install graphifyy` (pacote PyPI é `graphifyy`, com duplo-y; o comando é `graphify`). Fallback: `pipx install graphifyy` ou `pip install graphifyy`. Após instalar, checar `graphify --version` novamente.
- **Registrar nas 5 plataformas (project-scoped):** um a um, tolerando já-instalado:
  - `graphify claude install --project`
  - `graphify codex install --project`
  - `graphify kilo install --project`
  - `graphify copilot install --project`
  - `graphify antigravity install --project` (escreve em `.agents/rules` + `.agents/workflows`; se a flag `--project` não for aceita, rodar sem a flag e reportar).
- **Build inicial:** `graphify .` (no PowerShell usar `graphify .`, **sem** a barra inicial; a barra é separador de path no PowerShell).
- **Pós-build / commit:** sugerir `git add` dos arquivos criados pelo graphify (skill files registrados + `graphify-out/`). Informar `.gitignore` mínimo: `graphify-out/cost.json`. Lembrar que `graphify-out/` é feito para ser commitado em equipe.
- **Uso contínuo (referência):** listar comandos-chave `graphify query`, `graphify path`, `graphify explain`, `graphify hook install` (auto-rebuild no commit), `graphify --update`.

Restrições: não sobrescrever adapters existentes sem comparar; respeitar `LINGUAGEM_PROJETO`; não rodar build se o usuário pedir só instalação (parâmetro opcional `--sem-build`).

### 2. `.agents/skills/graphify/scripts/instalar_graphify.ps1`

Automação Windows (shell do usuário) que executa deterministicamente: detecta/instala uv → instala `graphifyy` via uv → roda os 5 `graphify <plataforma> install --project` → `graphify .`. Reduz overhead de tokens. Deve ser idempotente (verifica antes de cada ação).

### 3. `.agents/skills/graphify/scripts/instalar_graphify.sh` (espelho Unix)

Mesma lógica para macOS/Linux (curl installer do uv, comandos equivalentes).

### 4. Integração com `init`

Em `.agents/skills/init/SKILL.md`, etapa **4. Finalizar**: adicionar subitem opcional "Oferecer mapeamento com graphify" e uma nota no topo indicando que `graphify` pode ser acionada na sequência (ou junto) para instalar/registrar o knowledge graph. Manter como passo **opcional** (o usuário pediu "pode ser ou não acionada").

### 5. Documentação (commit `docs` separado)

- Atualizar `README.md`: tabela "Skills disponíveis" ganha linha `graphify`; ajustar contagem de skills (16 → 18, incluindo `og-generator` + `graphify`) nas referências "16 skills".
- (Opcional) mencionar graphify no pipeline de contexto.

## Riscos

- `winget`/`uv` podem exigir reinicialização do terminal para atualizar PATH — o guard pós-instalação (`graphify --version`) detecta e instrui `uv tool update-shell` / novo terminal.
- `graphify antigravity install --project` pode não aceitar a flag → tratar com fallback sem `--project`.
- Em projeto recém-criado (vazio), `graphify .` gera grafo pequeno — aceitável; é AST local, sem custo de API para código.
- Conflito de escrita em `.agents/rules` (antigravity) com regras existentes do template — graphify anexa, não sobrescreve; verificar após o registro.

## Validação

1. `git status` mostra `.agents/skills/graphify/` novo e edição em `init/SKILL.md`.
2. Acionar a skill neste repo (teste): `graphify --version` ausente → instala uv+CLI → registra 5 plataformas (`--project`) → `graphify .` cria `graphify-out/`.
3. Conferir criação dos arquivos de registro por plataforma (ex.: `.kilo/command/graphify.md`, `.agents/rules/*graphify*`, `.codex/hooks.json`, etc.).
4. `git add` dos arquivos e commit conforme skill `commit` (separar `feat` da skill de `docs` do README).
5. Criar projeto novo via `init` e confirmar que `graphify` está disponível e acionável na sequência.
