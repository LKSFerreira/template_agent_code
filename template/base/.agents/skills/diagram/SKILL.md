---
name: diagram
alias: diagrama_executivo
description: Creates and styles executive-grade diagrams, flowcharts, and architecture maps with Mermaid and the ELK layout engine (Dark Slate palette, orthogonal 90-degree geometry, left-aligned typography, semantic node IDs). Use with /diagram, "cria um diagrama", "gera um fluxograma", "desenha a arquitetura", "desenha o fluxo". Do not use for charts of numeric data, UI mockups, or when the repository already defines a different diagram standard.
tags: [diagrama, mermaid, elk, fluxograma, arquitetura, visual, design-system, grafico]
triggers: ["/diagram", "cria um diagrama", "gera um fluxograma", "desenha a arquitetura", "diagrama mermaid", "fluxo visual", "arquitetura visual", "desenha o fluxo", "faz um diagrama", "desenhe o fluxo"]
---

# Purpose

Establish the engineering and visual standard for diagrams, process flowcharts, and architecture maps: sober, elegant, executive-ready representations whose source stays semantic, so that any person or LLM can audit the structure by reading the Markdown alone.

**Use when:** the user asks for a diagram, flowchart, architecture map, or visual flow of a process or system.

**Do not use when:**

| Situation | Alternative |
|:---|:---|
| Charts of numeric data (bars, lines, pies) | A charting tool or library |
| UI screens or mockups | `/front` |
| The repository already defines its own diagram/design standard | Follow the repository standard |
| A one-box or two-box sketch that a plain list explains better | A list or table in the document |

## Language Boundary (Mandatory)

Instructions in this file are in English solely for internal agent control. All text rendered inside diagrams (titles, node text, edge labels), explanations, and user dialogue MUST remain strictly in Brazilian Portuguese (`pt-BR`).

# Prerequisites

- A Markdown viewer with Mermaid.js v10.4+ and the ELK (Eclipse Layout Kernel) engine.
- Every diagram declares `layout: elk` in the init block.
- Resources of this skill: `resources/template_executivo_elk.md` (starting file with the init block and classes), `resources/paleta_cores.md` (colors and roles), `examples/fluxo_exemplo.md` (complete example).

# Visual Standard

1. **Dark Slate palette.** Node fill `#182232`; secondary containers `#0f172a`; text `#f8fafc` / `#e2e8f0`. Borders by role: master/orchestrator in silver (`#cbd5e1`, `2px`), pillar 1 core/domain/identity in steel blue, pillar 2 operation/execution in bronze, pillar 3 governance/result in sage green. Exact values in `resources/paleta_cores.md`.
2. **Orthogonal symmetric geometry.** Only 90-degree connections, no diagonals crossing other boxes. When a parent distributes flow to several children, the lines leave the parent's base from separate, symmetric ports and run in parallel. Arrows are sharp, `stroke-width: 2px`, color `#94a3b8`.
3. **Left-aligned typography.** Box content uses `text-align: left;`. The title is separated from the items by `<hr/>`. The inner container has `white-space: nowrap;` and line breaks are manual with `<br/>`.
4. **Semantic IDs (human + LLM).** Node IDs state the engineering role, never `A`, `B`, `node1`, `box2`. Examples: `requisicaoEntrada`, `condicaoSessao`, `gravacaoAtomica`, `notificacaoAssincrona`.
5. **Anti-cut SVG rule (non-negotiable).** The init block must keep the `themeCSS` that forces `white-space: nowrap !important; overflow: visible !important;` on `.edgeLabel`, its `span`, `div`, and `foreignObject`. Compound edge labels use non-breaking spaces: `-->|&nbsp;Texto&nbsp;do&nbsp;rótulo&nbsp;|`.

# Banned

- Neon or saturated colors (hot pink, lime, fluorescent cyan, radioactive yellow).
- Automatic wrapping: never rely on Mermaid's `wrappingWidth`; no word may be cut by the box border.
- Visual pollution: shadows or glow (`drop-shadow`), artificial fork nodes (empty circles or ghost nodes to force routing), lines that graze the walls of adjacent boxes.

# Execution Workflow

1. **Define the topology and IDs.** Identify the master/entry node, the main branches (pillars), and the decision gates. Write the semantic IDs before drawing.
2. **Start from the template.** Copy the init block and the `classDef` list verbatim from `resources/template_executivo_elk.md`. Do not retype or simplify the `themeCSS`.
3. **Model the nodes with semantic shapes.**
   - `([ ... ])` event, trigger, start, end (pill)
   - `[( ... )]` database or storage (cylinder)
   - `[/ ... /]` user action or input (parallelogram)
   - `[[ ... ]]` sub-process or external module (double border)
   - `{ ... }` decision (diamond)
   - `[" ... "]` server or core service (rounded rectangle)

   Each process box follows the shell used in the template: a `div` with `text-align: left; white-space: nowrap; padding: 10px 18px;`, a bold title, `<hr/>`, then items separated by `<br/>`.
4. **Connect with clean geometry.** Use a `TITULO` node at the top linked by an invisible link (`TITULO ~~~ firstNode`) and keep `linkStyle 0` transparent, as in the template. Label edges with `&nbsp;`.
5. **Apply classes.** Assign each node to a class by role (`master`, `pilarAcoLeft`, `pilarAcoCenter`, `pilarBronze`, `pilarSalvia`, `decisao`). Do not invent new colors.
6. **Verify and deliver.** Run the Definition of Done below. Deliver the diagram in a ```` ```mermaid ```` block inside the requested Markdown file, or in the reply when no file was requested. Write texts in `pt-BR`.

# Confirmation Gates

Stop and ask the user before:
- Overwriting an existing diagram in a document (show what changes first).
- Changing the palette or dropping a rule of this standard (for example, using a light theme).

Choosing the file where the diagram goes is not a gate: put it where the user indicated, or in the reply.

# Rules and Constraints

- **Do:** keep the diagram faithful to the real flow; read the code or document that describes it instead of guessing; keep each box short (a title and up to 4 items).
- **Do not:** invent steps, components, or integrations that were not verified; reuse the example's text as if it were the user's flow; leave template placeholder text.
- When the flow has more than about 12 nodes, split it into linked diagrams instead of one dense picture.

# Definition of Done

- [ ] Lines are orthogonal (90 degrees) and parent outputs leave from symmetric ports.
- [ ] Node fill is `#182232` / `#0f172a`, with no shadows or glow.
- [ ] Borders use only the four closed colors (silver, steel blue, bronze, sage).
- [ ] Every node has `text-align: left;` (or centered by class for events/decisions), `white-space: nowrap;`, and an `<hr/>` separator.
- [ ] The init block contains the `themeCSS` with `.edgeLabel { white-space: nowrap !important; overflow: visible !important; }`.
- [ ] Compound edge labels use `&nbsp;`.
- [ ] All node IDs are semantic.
- [ ] No text from the example or template remains, and no word is truncated.
- [ ] Texts are in `pt-BR`.
