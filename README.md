# LKSFerreira - Template Multiagente

Template universal para desenvolvimento assistido por IA. Funciona com **qualquer agente** (Copilot, Gemini, Codex, Claude Code) via `AGENTS.md`, sem reconfiguração.

Este repositório só mantém o template. O desenvolvimento acontece nos projetos que ele gera.

## Quick Start

```bash
# 1. Crie o repositório de destino
mkdir meu-projeto && cd meu-projeto && git init

# 2. Rode o inicializador a partir deste template
cd ~/Documents/GitHub/template_agent_code
./init.sh
# → Informe o caminho de meu-projeto/
# → Escolha o contexto: Negócio ou Estudo
# → Escolha: com ou sem Docker (e a stack)

# 3. Pronto. Abra no agente de sua preferência e trabalhe.
```

## Contextos

| | Negócio | Estudo |
|---|---|---|
| Para quê | Produto ou sistema que vai para produção | Aprendizado e prática |
| Perfil do agente | Arquiteto de Software Sênior + DevOps | Mentor Técnico + Professor |
| Foco | Produção, Clean Code, segurança, automação | Fundamentos, clareza, prática deliberada |
| Regras e skills comuns | ✅ | ✅ |
| Decisões de arquitetura (ADR): regra e skill `/adr` | ✅ | — |
| Regra de API HTTP (`api.md`) | ✅ | — |
| Método de ensino (`ensino.md`), glossário e apostila | — | ✅ |
| Banco de dados (`banco.md`), `python.md`, `git.md` trunk-based | ✅ | ✅ |

## O que é gerado

```
meu-projeto/
├── AGENTS.md                         ← Ponto de entrada universal (vem do contexto)
├── README.md                         ← Vem do contexto
├── ROADMAP.md                        ← Mapa: milestones, contexto e tarefas
├── HISTORY.md                        ← Entregas concluídas
├── .gitignore, .editorconfig, .gitattributes
├── .agents/
│   ├── rules/                        ← Regras de comportamento
│   ├── skills/                       ← Skills executáveis
│   └── templates/                    ← Docker e modelo de skill
├── .metadocs/
│   ├── implementation_plan/          ← Planos ativos e a fila de implementação
│   ├── implemented/                  ← Planos concluídos
│   └── architecture_decision_record/ ← ADRs (só Negócio)
├── dev.sh, .dev.env.example          ← (só com Docker) sobe o ambiente e documenta os ajustes
└── .docker/                          ← (só com Docker) compose e Dockerfile
```

O `AGENTS.md` é o padrão de mercado e é lido por qualquer agente. Troque de agente a qualquer momento: as skills funcionam em todos.

## Como os documentos se relacionam

| Arquivo | Papel |
|---|---|
| `ROADMAP.md` | **Mapa**: milestones, contexto e tarefas. Não ordena a implementação. |
| `.metadocs/implementation_plan/README.md` | **Fila**: a ordem de implementação dos planos e o motivo de cada posição. |
| `.metadocs/implementation_plan/IP-NNNN_assunto.md` | Plano completo. O número é identidade e nunca muda. |
| `.metadocs/architecture_decision_record/ADR-NNNN_assunto.md` | Decisão já tomada, com alternativas e consequências (Negócio). |
| `HISTORY.md` | O que já foi entregue. |

```
/plan cria o plano → entra na fila → aprovação → implementação → /feat promove para implemented/
                                                                        ↓
                                                      atualiza HISTORY.md + marca tarefa no ROADMAP.md
```

## Ambiente Docker (opcional)

Com Docker escolhido, o projeto recebe o `dev.sh`:

```bash
./dev.sh                    # valida, sobe com --wait e acompanha os logs
./dev.sh --build            # reconstrói as imagens
./dev.sh --no-logs          # sobe sem acompanhar os logs
./dev.sh exec <comando>     # executa um comando no serviço principal
```

Ajustes por projeto (arquivos compose, serviço, URL, comando de seed) ficam em um `.dev.env`, sem editar o script. Copie o `.dev.env.example` para `.dev.env` (arquivo local, não versionado) e descomente só o que precisar; todas as variáveis são opcionais e estão documentadas nos dois arquivos.

## Requisitos

- **Bash** e **Git** para o `init.sh`.
- **Python 3.10+** nos projetos gerados, apenas para o `planos.py` da skill `organize-plans` (usa só a biblioteca padrão).
- **Docker**, se o ambiente Docker for escolhido.

## Skills disponíveis (21; 22 no contexto Negócio)

| Comando | Descrição |
|---|---|
| `/plan` | Planejar antes de codar (plano de implementação) |
| `/organize-plans` | Numerar, nomear e ordenar os planos (`IP-NNNN` + fila) |
| `/adr` | Registrar uma decisão de arquitetura ou de negócio (só Negócio) |
| `/feat` | Finalizar feature e promover o plano |
| `/commit` | Commits atômicos padronizados |
| `/pr` | Texto de Pull Request |
| `/review` | Revisão de código |
| `/sync` | Sincronização de contexto |
| `/init` | Inicialização de projeto |
| `/docker` | Setup Docker |
| `/tests` | Planejamento de testes |
| `/deps` | Gerenciar dependências |
| `/db` | Mudanças de banco |
| `/env` | Variáveis de ambiente |
| `/diag` | Diagnóstico de erros |
| `/front` | Frontend JS/TS |
| `/diagram` | Diagramas Mermaid/ELK em padrão executivo |
| `/create-skill` | Criar nova skill |
| `/find` | Buscar skills no marketplace (skills.sh) |
| `/web` | Pesquisa web |
| `/og-generator` | Gera a imagem og-share.png |
| `/graphify` | Instala e mapeia o projeto em knowledge graph |

Não precisa decorar: o agente escolhe a skill pela intenção do que você pede.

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
        ├── negocio/        ← AGENTS.md, README.md e extras/ (ADR e api.md)
        └── estudo/         ← AGENTS.md, README.md e extras/ (ensino, glossário e apostila)
```

## Convenções

- `AGENTS.md` é o único ponto de entrada para agentes e é gerado a partir de `template/contexto/`.
- Instruções de controle (regras e skills) em inglês; todo conteúdo e saída do projeto em pt-BR.
- Push, tag e PR só com pedido explícito. Commit sem perguntar só para mudança sem impacto; o resto fica sem commit para revisão (`git.md`, seção Authorization).
