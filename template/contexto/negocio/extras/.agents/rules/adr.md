---
trigger: model_decision
description: Quando e como registrar decisões de arquitetura e de negócio (ADR) em .metadocs/architecture_decision_record/.
---

# Registro de decisões (ADR)

Uma ADR registra uma decisão já tomada, com o contexto, as alternativas descartadas e as consequências. O objetivo é que, meses depois, qualquer pessoa entenda **por que** o projeto é como é.

## Quando criar

Crie uma ADR quando a decisão tiver alternativas reais **e** consequência duradoura, por exemplo: banco de dados, arquitetura, stack, autenticação, modelo de preço, padrão de API, abandono de uma tecnologia.

Não crie para escolhas reversíveis em minutos, correções de bug ou detalhes de implementação. Esses ficam no commit ou no `HISTORY.md`.

## Como criar

O caminho rápido é a skill `/adr` (`.agents/skills/adr/`), que preenche a ADR a partir da conversa. O passo a passo abaixo vale para quem escreve à mão.

1. Copie `.metadocs/architecture_decision_record/ADR-0000_modelo.md` para `ADR-NNNN_assunto.md`, com o próximo número livre (quatro dígitos, sem reaproveitar números).
2. Preencha o cabeçalho e todas as seções do modelo. Seção sem conteúdo diz o motivo, não fica vazia.
3. Se a decisão veio junto com uma entrega, registre a entrega no `HISTORY.md` com link para a ADR. Decisão sozinha não precisa de entrada.

## Status

| `status` | Significa |
| --- | --- |
| `proposta` | Em discussão, ainda não decidida. |
| `vigente` | Decidida e em vigor. |
| `substituida` | Trocada por outra ADR; `substituido_por` aponta para ela. |
| `descartada` | Não foi adotada; o motivo fica no texto. |

## Regras

- **A ADR documenta, não trava.** Ela nunca é pré-requisito para implementar nem passa por etapa de aprovação: registra-se a decisão logo depois de tomada.

- **Uma ADR decidida não é reescrita.** Se a decisão mudar, crie uma nova ADR que a substitui: preencha `substitui` na nova e `substituido_por` na antiga, e mude a antiga para `substituida`. Correções de forma (erro de digitação, link quebrado) podem ser feitas direto.
- Quem decidiu fica em `decidido_por`. Pendências abertas ficam em `pendencias` até serem resolvidas.
- Datas em `AAAA-MM-DD` e caminhos relativos à raiz do repositório.
- Texto em pt-BR.
