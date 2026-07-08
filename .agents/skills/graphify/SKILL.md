---
name: graphify
alias: mapear_grafo
description: Instala e registra o graphify (knowledge graph local do projeto) em todas as harnesses e gera o grafo inicial. Use ao pedir para "mapear o projeto", "usar graphify", "instalar graphify" ou junto com a skill init.
tags: [graphify, knowledge-graph, mapeamento, install, projeto, contexto]
triggers: ["usa o graphify", "instala o graphify", "mapeia o projeto", "knowledge graph", "graphify", "gera o grafo", "mapear código"]
---

# Propósito

Deixar o `graphify` disponível em **todos os projetos**, independente da harness/LLM em uso. O graphify mapeia código, docs, PDFs, imagens e vídeos em um knowledge graph local e consultável (`graphify query`, `graphify path`, `graphify explain`), substituindo greps manuais.

O código é parseado localmente via tree-sitter (sem LLM, nada sai da máquina). Apenas a passada semântica sobre docs/mídia usa o modelo da harness, se configurado.

Esta skill pode ser acionada sozinha (`/graphify`) ou junto com a skill `init`. Ela é **idempotente**: sempre checa a instalação antes de agir.

# Pré-requisitos

- Shell com acesso a `winget` (Windows) ou `curl` + `sh` (Unix) para bootstrap do `uv`, caso ausente.
- Permissão para instalar o CLI `graphifyy` (via `uv`/`pipx`) e escrever arquivos de registro no projeto (`--project`).

# Instruções de Execução

## 1. Guard de instalação (lazy-install)

Verifique se o CLI já existe:

```bash
graphify --version
```

Se o comando falhar (`command not found`), siga para a etapa 2. Se existir, pule para a etapa 3.

> No PowerShell, use `graphify .` (sem a barra inicial) em vez de `/graphify .` — a barra é separador de path no PowerShell.

## 2. Instalar o CLI `graphify`

O pacote PyPI oficial é **`graphifyy`** (duplo-y); o comando resultante é `graphify`.

### 2.1. Garantir o `uv`

```bash
uv --version
```

Se ausente:

- Windows: `winget install astral-sh.uv`
- Unix: `curl -LsSf https://astral.sh/uv/install.sh | sh`

Depois: `uv tool update-shell` e abra um novo terminal se o binário não for encontrado.

### 2.2. Instalar o pacote

```bash
uv tool install graphifyy
```

Fallbacks, se `uv` não for viável:

```bash
pipx install graphifyy
# ou
pip install graphifyy
```

Confirme: `graphify --version`. Se ainda não for encontrado após `uv`/`pipx`, rode `uv tool update-shell` (ou `pipx ensurepath`) e abra um novo terminal.

## 3. Registrar nas 5 plataformas (project-scoped)

Rode um a um, tolerando instalações já existentes. O flag `--project` escreve os arquivos dentro do repo (committáveis):

```bash
graphify claude install --project
graphify codex install --project
graphify kilo install --project
graphify copilot install --project
graphify antigravity install --project
```

- **Antigravity** escreve em `.agents/rules` + `.agents/workflows`. Se a flag `--project` não for aceita por essa subação, rode sem a flag e reporte o local dos arquivos.
- **Kilo** também cria o comando nativo `.kilo/command/graphify.md` e o plugin `.kilo/plugins/graphify.js` + registro em `.kilo/kilo.json`/`.kilo.jsonc`.

## 4. Gerar o grafo inicial

```bash
graphify .
```

Isso cria `graphify-out/`:

```
graphify-out/
├── graph.html       abra no navegador — nós clicáveis, filtros, busca
├── GRAPH_REPORT.md  destaques: conceitos-chave, conexões surpreendentes, perguntas sugeridas
└── graph.json       o grafo completo — consulte sem reler arquivos
```

Para projeto recém-criado (poucos arquivos), o grafo será pequeno; o código é AST local, sem custo de API.

## 5. Versionar e manter

Sugira o `git add` dos arquivos criados pelo registro e de `graphify-out/` (feito para ser commitado em equipe). Adicione ao `.gitignore`:

```
graphify-out/cost.json
```

Comandos de uso contínuo:

```bash
graphify query "o que conecta auth ao banco?"
graphify path "UserService" "DatabasePool"
graphify explain "RateLimiter"
graphify hook install     # reconstrói o grafo a cada commit (AST, sem custo de API)
graphify . --update       # re-extrai apenas arquivos alterados
```

# Regras e Restrições

- **Idempotência:** sempre checar `graphify --version` antes de instalar; não reinstalar se já presente.
- **Escopo:** usar `--project` para que os arquivos de registro e `graphify-out/` vivam no repo e possam ser commitados.
- **Não sobrescrever sem comparar:** se o registro escrever sobre adapters existentes (ex.: `AGENTS.md`, `.agents/rules`), confira o diff antes de confirmar.
- **Sem build se não pedido:** se o usuário quiser só a instalação/registro, use a variação `--sem-build` e pule a etapa 4.
- **Não commitar automaticamente:** o agente só sugere o `git add`; o commit segue a skill `commit`, sob pedido explícito.
- **Respeitar `LINGUAGEM_PROJETO`:** o graphify é agnóstico a stack (tree-sitter cobre ~40 linguagens); nada muda no manifesto do projeto.

# Exemplo de uso

```text
Usuário: "usa o graphify no projeto"
Agente:
  1. graphify --version          → ausente
  2. winget install astral-sh.uv → uv tool install graphifyy
  3. graphify claude install --project
     graphify codex install --project
     graphify kilo install --project
     graphify copilot install --project
     graphify antigravity install --project
  4. graphify .                  → cria graphify-out/
  5. sugere: git add .kilo .codex .claude .agents graphify-out/ (conforme plataformas)
```
