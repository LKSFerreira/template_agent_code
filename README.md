# LKSFerreira - Template Multiagente

Template universal para desenvolvimento assistido por IA. Funciona com **qualquer agente** (Copilot, Gemini, Codex, Claude Code) via `AGENTS.md`, sem reconfiguração.

## Quick Start — Repositório Novo

```bash
# 1. Crie o repositório
mkdir meu-projeto && cd meu-projeto && git init

# 2. Rode o inicializador (a partir deste template)
cd ~/Documents/GitHub/template_agent_code
./init.sh
# → Informe o caminho do meu-projeto/
# → Escolha: negócio ou estudo
# → Escolha: com ou sem Docker

# 3. Pronto. Abra no agente de sua preferência e trabalhe.
```

### O que é gerado

```
meu-projeto/
├── AGENTS.md                         ← Ponto de entrada universal
├── README.md
├── ROADMAP.md                        ← Planejamento
├── HISTORY.md                        ← Entregas concluídas
├── .agents/
│   ├── rules/                        ← Regras de comportamento
│   ├── skills/                       ← 20 skills executáveis
│   └── templates/                    ← Docker (se escolhido)
├── .metadocs/
│   ├── implementation_plan/          ← Planos ativos
│   └── implemented/                  ← Registros de entrega
└── .docker/                          ← (opcional)
```

### Compatibilidade automática

O `AGENTS.md` é o padrão de mercado e é lido por Copilot, Codex, Gemini, Claude Code e demais agentes, sem configuração extra.

Troque de agente a qualquer momento. Skills como `/commit`, `/sync`, `/pr` funcionam em qualquer plataforma.

## Pipeline de documentação

```
Ideia → cria em .metadocs/implementation_plan/ → trabalha → /feat move para implemented/
                                                                  ↓
                                                     atualiza HISTORY.md + ROADMAP.md
```

## Skills disponíveis (20)

| Comando | Descrição |
|---|---|
| `/commit` | Commits atômicos padronizados |
| `/pr` | Texto de Pull Request |
| `/sync` | Sincronização de contexto |
| `/init` | Inicialização de projeto |
| `/docker` | Setup Docker |
| `/tests` | Planejamento de testes |
| `/review` | Revisão de código |
| `/deps` | Gerenciar dependências |
| `/db` | Mudanças de banco |
| `/env` | Variáveis de ambiente |
| `/diag` | Diagnóstico de erros |
| `/plan` | Planejar antes de codar (plano de implementação) |
| `/organize-plans` | Numerar, nomear e ordenar os planos (`IP-NNNN` + fila) |
| `/adr` | Registrar uma decisão (ADR). Só no contexto Negócio |
| `/feat` | Finalizar feature |
| `/front` | Frontend JS/TS |
| `/create-skill` | Criar nova skill |
| `/find` | Buscar skills no marketplace (skills.sh) |
| `/web` | Pesquisa web |
| `/og-generator` | Gera imagem og-share.png |
| `/graphify` | Instala e mapeia o projeto em knowledge graph |

Não precisa decorar — o agente sabe qual skill usar pela intenção do que você pede.

## Estrutura deste repositório

```
template_agent_code/
├── README.md
├── init.sh                 ← copia o template para o projeto de destino
└── template/
    ├── base/               ← copiado sempre, na íntegra, para a raiz do destino
    │   ├── .agents/        ← rules/, skills/ e templates/ (.docker, skills/_template)
    │   ├── .metadocs/
    │   ├── ROADMAP.md, HISTORY.md
    │   └── .gitignore, .editorconfig, .gitattributes
    └── contexto/           ← só o escolhido vai para o destino
        ├── negocio/        ← AGENTS.md, README.md e extras/ (ADR). Arquiteto + DevOps
        └── estudo/         ← AGENTS.md e README.md (Mentor + Professor)
```

- Este repositório não é para desenvolvimento: ele só mantém o template.
- `AGENTS.md` é o único ponto de entrada para agentes e é gerado a partir de `template/contexto/`.
- Diretórios e frontmatter em inglês. Conteúdo em pt-BR.
- Commits, push e PRs só quando solicitados explicitamente.
