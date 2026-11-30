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
| --- | --- | --- |
| Para quê | Produto ou sistema que vai para produção | Aprendizado e prática |
| Perfil do agente | Arquiteto de Software Sênior + DevOps | Mentor Técnico + Professor |
| Foco | Produção, Clean Code, segurança, automação | Fundamentos, clareza, prática deliberada |
| Regras e skills comuns (`code`, `workflow`, `trabalho_com_o_fundador`, `/plan`, `/executar`, `/sync`) | ✅ | ✅ |
| Decisões do projeto (`DEC-NNNN`): regra e skill `/decisao` | ✅ | - |
| Regra de API HTTP (`api.md`) | ✅ | - |
| Método de ensino (`ensino.md`), glossário e apostila | - | ✅ |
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
│   ├── rules/                        ← Regras de comportamento + testes-guarda em tests/
│   ├── skills/                       ← Skills executáveis
│   └── templates/                    ← Docker, metadados e modelos
├── .metadocs/
│   ├── implementation_plan/          ← Planos ativos e a fila de implementação
│   ├── implemented/                  ← Planos concluídos
│   └── decisoes/                     ← DECs, encerradas/ e assuntos/ (só Negócio)
├── dev.sh, .dev.env.example          ← (só com Docker) sobe o ambiente e documenta os ajustes
└── .docker/                          ← (só com Docker) compose e Dockerfile
```

O `AGENTS.md` é o padrão de mercado e é lido por qualquer agente. Troque de agente a qualquer momento: as skills funcionam em todos.

## Como os documentos se relacionam

| Arquivo | Papel |
| --- | --- |
| `ROADMAP.md` | **Mapa**: milestones, contexto e tarefas. Não ordena a implementação. |
| `.metadocs/implementation_plan/README.md` | **Fila**: a ordem de implementação dos planos e o motivo de cada posição. |
| `.metadocs/implementation_plan/IP-NNNN_assunto.md` | Plano completo (com dificuldade, partes e registros `"Execução da Parte N"`). |
| `.metadocs/decisoes/DEC-NNNN_assunto.md` | Decisão já tomada e imutável, agrupada por assunto (Negócio). |
| `HISTORY.md` | O que já foi entregue. |

```
/sync retoma → /plan cria o plano → entra na fila → aprovação → /executar (parte por parte) → /feat promove para implemented/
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
- **Python 3.10+** nos projetos gerados, para os scripts das skills `organize-plans` (`planos.py`) e `decisao` (`decisoes.py`) (usam só a biblioteca padrão).
- **Docker**, se o ambiente Docker for escolhido.

## Skills disponíveis (21; 22 no contexto Negócio)

| Comando | Descrição |
| --- | --- |
| `/sync` | Retomar o contexto pelo repositório e conferir divergências |
| `/plan` | Planejar ou revisar antes de codar (plano de implementação completo) |
| `/executar` | Executar plano aprovado, uma parte por vez, com evidências |
| `/organize-plans` | Numerar, nomear, ordenar planos (`IP-NNNN` + fila) e atualizar painel de progresso |
| `/decisao` | Registrar, substituir ou descartar uma decisão (`DEC-NNNN`, só Negócio) |
| `/feat` | Finalizar feature e promover o plano |
| `/commit` | Commits atômicos padronizados |
| `/pr` | Texto de Pull Request |
| `/review` | Revisão de código |
| `/init` | Inicialização de projeto |
| `/docker` | Setup Docker |
| `/tests` | Planejamento e execução de testes |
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

Não precisa decorar: o agente escolhe a skill pela intenção do que você pede.

## Estrutura deste repositório

```
template_agent_code/
├── README.md
├── init.sh                 ← copia o template para o projeto de destino
└── template/
    ├── base/               ← copiado sempre, na íntegra, para a raiz do destino
    │   ├── .agents/        ← rules/, skills/ e templates/ (.docker, modelos)
    │   ├── .metadocs/
    │   ├── ROADMAP.md, HISTORY.md
    │   └── .gitignore, .editorconfig, .gitattributes
    └── contexto/           ← só o escolhido vai para o destino
        ├── negocio/        ← AGENTS.md, README.md e extras/ (DEC e api.md)
        └── estudo/         ← AGENTS.md, README.md e extras/ (ensino, glossário e apostila)
```

## Convenções

- `AGENTS.md` é o único ponto de entrada para agentes e é gerado a partir de `template/contexto/`.
- Instruções de controle (regras e skills) em inglês; todo conteúdo e saída do projeto em pt-BR, sem travessões.
- Push, tag e PR só com pedido explícito. Commit sem perguntar só para mudança sem impacto; o resto fica sem commit para revisão (`git.md`, seção Authorization).
