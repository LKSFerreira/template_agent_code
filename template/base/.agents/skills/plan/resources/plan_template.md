---
titulo: {{título curto do plano}}
tipo: plano
status: proposto
nivel_de_dificuldade: {{facil | medio | dificil | extremo}}
criado_em: {{AAAA-MM-DD}}
atualizado_em: {{AAAA-MM-DD}}
implementado_em: null
homologado_em: null
responsaveis: [{{nome}}]
relacionados: []
evidencias: []
pendencias: []
substitui: []
substituido_por: null
---

<!--
Instruções para o agente (remova este comentário do resultado):
- Preencha todo marcador {{campo}} com fatos verificados no repositório. Nenhum {{...}} pode sobrar.
- Escale o plano ao tamanho do trabalho:
  - Pequeno (correção ou ajuste pontual): seções 1, 2, 5 e 7.
  - Médio: seções 1 a 7 e 9.
  - Grande ou arriscado: todas as seções.
  Seção que não se aplica ao tamanho escolhido é omitida; seção mantida sem conteúdo diz "Não se aplica" e o motivo.
- Decisão com alternativas reais e consequência duradoura vira DEC (se o projeto usa .metadocs/decisoes/) via /decisao após aprovação, e a seção 4 cita o número DEC-NNNN.
- Não implemente nada: este documento só planeja e aguarda aprovação.
-->

# {{título curto do plano}}

**Origem:** {{conversa, ROADMAP, incidente ou /sync}}
**Revisor:** {{nome}} (aprovação explícita antes de codificar)
**Dificuldade:** {{Fácil | Médio | Difícil | Extremo}}. {{motivo em uma ou duas frases; critérios na skill organize-plans, regra 6}}

## 1. Contexto e motivação

{{Situação atual do produto ou repositório em um parágrafo, e por que este pacote é feito agora.}}

## 2. Objetivos e não-objetivos

### Objetivos

| Entrega | Resultado mensurável |
| --- | --- |
| {{Parte 1: assunto}} | {{como saber que ficou pronta}} |

### Não-objetivos

| Item | Motivo de exclusão |
| --- | --- |
| {{item}} | {{motivo}} |

## 3. Estado atual (baseline auditada)

| Área | Situação no código | Arquivos |
| --- | --- | --- |
| {{área}} | {{o que existe hoje}} | `{{caminho}}` |

Lacunas entre o que o checklist ou a documentação afirmam e o que o código tem: {{lacunas ou "Nenhuma"}}.

## 4. Decisões de desenho

### D1 - {{nome da decisão}}

- **Escolha:** {{o que será feito}}
- **Por quê:** {{justificativa}}
- **Alternativas rejeitadas:** {{opções e motivo}}
- **Trade-off:** {{custo aceito}}

## 5. Como implementar

### Parte 1: {{assunto}}

| Arquivo | Mudança |
| --- | --- |
| `{{caminho}}` | {{o que muda}} |

**Passos:** {{sequência de passos}}

**Testes mínimos:** {{o que provar}}

**Operação e variáveis de ambiente (se houver):** {{itens ou "Não se aplica"}}

## 6. Ordem de entrega

{{Ordem das partes e a razão (dependência ou risco). Commits lógicos sugeridos só são executados sob pedido.}}

## 7. Critérios de aceite

- [ ] {{critério objetivo e verificável}}
- [ ] Testes automatizados relevantes aprovados
- [ ] Lint nos arquivos alterados
- [ ] `ROADMAP.md` atualizado se o item era tarefa listada
- [ ] Plano promovido com `/feat` **depois** da implementação

## 8. Riscos e mitigações

| Risco | Impacto | Mitigação |
| --- | --- | --- |
| {{risco}} | {{impacto}} | {{mitigação}} |

## 9. Perguntas abertas para o revisor

1. {{pergunta}}

## 10. Depois da aprovação

1. Incorporar as correções do revisor neste arquivo e atualizar `status` e `atualizado_em`.
2. Executar via `/executar`, uma parte por vez, somente no escopo aprovado.
3. Validar com testes e lint da stack.
4. Commit e push só com autorização.
5. `/feat` para promover este plano a `.metadocs/implemented/`.

---

Documento de planejamento. **Não implementa código.** Aguarda revisão humana.
