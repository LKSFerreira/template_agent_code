# Paleta de Cores Executiva e Sóbria (Dark Slate)

Referência da paleta usada nos diagramas da skill `diagram`: alto contraste, elegância e nenhuma poluição visual. Se o repositório definir outro padrão visual, o padrão do repositório prevalece.

## 1. Superfície e fundo

| Elemento | HEX | Conceito | Uso |
|:---|:---|:---|:---|
| Fundo geral do canvas | `#0f172a` | Dark Slate 900 | Fundo da página ou do contêiner Mermaid. |
| Fundo dos nós | `#182232` | Dark Slate Executivo | Preenchimento padrão de todos os retângulos de etapa. |
| Fundo de gates e decisões | `#0f172a` | Slate Profundo | Nós secundários, condicionais ou tracejados. |

## 2. Bordas (strokes)

As bordas nunca usam tons fluorescentes ou saturados. Cada cor representa um papel arquitetural, independente do domínio do projeto:

| Papel | HEX | Tonalidade | Aplicação típica |
|:---|:---|:---|:---|
| Mestre / orquestrador | `#cbd5e1` / `#e2e8f0` | Prata / Gelo | Nó raiz, ponto de entrada, orquestrador (`2px`). |
| Pilar 1: núcleo / domínio / identidade | `#477699` / `#60a5fa` | Azul Aço | Autenticação, contratos centrais, regras de domínio, controle de acesso. |
| Pilar 2: operação / execução | `#c28e46` / `#d97706` | Bronze / Ocre | Fluxos do usuário, integrações externas, jobs, processos de campo. |
| Pilar 3: governança / resultado | `#52796f` / `#87a96b` | Verde Sálvia | Persistência, auditoria, relatórios, logs, conclusão com sucesso. |
| Linhas de conexão | `#94a3b8` | Slate Neutro | Setas e conectores ortogonais (`stroke-width: 2px`). |
| Divisores internos (`<hr/>`) | `#334155` | Slate Intermediário | Linha sutil entre o cabeçalho e os itens do nó. |

## 3. Tipografia

| Elemento | HEX | Estilo |
|:---|:---|:---|
| Título da caixa | `#f8fafc` | Negrito (`<b>`), 13 a 14px. |
| Subtítulo / papel | `#94a3b8` | Normal, 11px. |
| Itens da lista | `#e2e8f0` | Normal, 12px, espaçamento compacto. |

## 4. Classes Mermaid prontas

As definições completas (`classDef`) estão em [template_executivo_elk.md](template_executivo_elk.md). Use sempre essas definições, sem criar variações de cor.
