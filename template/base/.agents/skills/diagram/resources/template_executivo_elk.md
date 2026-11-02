# Template Executivo Mermaid com Motor ELK (Padrão Base)

Copie o bloco abaixo para iniciar qualquer novo diagrama. Substitua os IDs e os textos mantendo rigorosamente a estrutura HTML, os formatos semânticos de nós e os seletores de classe.

```mermaid
%%{init: {
  'theme': 'base',
  'layout': 'elk',
  'elk': {'mergeEdges': false, 'nodePlacementStrategy': 'NETWORK_SIMPLEX'},
  'flowchart': {
    'defaultRenderer': 'elk',
    'curve': 'stepAfter',
    'wrappingWidth': 1300,
    'nodeSpacing': 50,
    'rankSpacing': 75,
    'padding': 24,
    'htmlLabels': true
  },
  'themeVariables': {
    'primaryColor': '#1e293b',
    'primaryTextColor': '#f8fafc',
    'primaryBorderColor': '#475569',
    'lineColor': '#94a3b8',
    'fontFamily': 'Inter, Segoe UI, sans-serif',
    'fontSize': '14px'
  },
  'themeCSS': 'svg [filter], g[filter], path[filter], rect[filter], polygon[filter], .node, .node *, .cluster, .cluster *, .label-container { filter: none !important; -webkit-filter: none !important; box-shadow: none !important; } .node div, .node span, .node foreignObject, .edgeLabel, .edgeLabel *, .edgeLabel span, .edgeLabel div, .edgeLabel foreignObject, .label foreignObject { white-space: nowrap !important; overflow: visible !important; } foreignObject { overflow: visible !important; } .edgeLabel, .edgeLabel span, .edgeLabel foreignObject, .edgeLabel div { white-space: nowrap !important; overflow: visible !important; } hr { border: 0 !important; border-top: 1px solid #334155 !important; margin: 6px 0 !important; width: 100% !important; } marker { overflow: visible !important; } marker path { fill: #94a3b8 !important; stroke: none !important; }'
}}%%
flowchart TD

  %% TÍTULO EXECUTIVO DESTACADO
  TITULO["<div style='text-align:center;white-space:nowrap;padding:10px 24px;'><b>TÍTULO DA ARQUITETURA OU FLUXOGRAMA EXECUTIVO</b></div>"]

  %% FORMAS SEMÂNTICAS NATIVAS MERMAID:
  %% ([ ... ]) = Eventos / Início / Fim (Pílula)
  %% [( ... )] = Banco de dados / Armazenamento (Cilindro)
  %% [/ ... /] = Ações do Usuário / Botões / Input (Paralelogramo)
  %% [[ ... ]] = Sub-processos / Despachos / Módulos Externos (Borda Dupla)
  %% { ... }   = Decisões Lógicas / Condições (Losango)
  %% [" ... "] = Componentes Principais / Servidores (Retângulo com Raio)

  eventoInicial(["<div style='text-align:center;white-space:nowrap;padding:10px 18px;'><b>EVENTO INICIAL OU TRIGGER</b><hr/>Gatilho de Disparo da Rotina</div>"])

  servicoPrincipal["<div style='text-align:left;white-space:nowrap;padding:10px 18px;'><b>COMPONENTE / SERVIÇO CORE</b><hr/>• Responsabilidade A<br/>• Responsabilidade B<br/>• Isolamento de Negócio</div>"]

  bancoDados[("<div style='text-align:left;white-space:nowrap;padding:10px 18px;'><b>PERSISTÊNCIA TRANSACIONAL</b><hr/>Banco relacional<br/>Gravação atômica com commit único</div>")]

  decisaoCondicional{"<div style='text-align:center;white-space:nowrap;padding:10px 14px;'><b>CONDIÇÃO<br/>ATENDIDA?</b></div>"}

  despachoModulo[["<div style='text-align:left;white-space:nowrap;padding:10px 18px;'><b>SUB-PROCESSO ASSÍNCRONO</b><hr/>Módulo Desacoplado de Execução</div>"]]

  acaoInterativa[/"<div style='text-align:center;white-space:nowrap;padding:10px 20px;'><b>🔘 AÇÃO DO USUÁRIO</b></div>"/]

  %% CONEXÕES SIMÉTRICAS COM ESPAÇAMENTOS SEGUROS
  TITULO ~~~ eventoInicial
  eventoInicial --> servicoPrincipal
  servicoPrincipal --> bancoDados
  servicoPrincipal --> decisaoCondicional
  decisaoCondicional -->|&nbsp;SIM&nbsp;| despachoModulo
  decisaoCondicional -->|&nbsp;NÃO&nbsp;| acaoInterativa

  %% DEFINIÇÃO DE CLASSES CORPORATIVAS DARK SLATE
  classDef master fill:#0f172a,stroke:#cbd5e1,stroke-width:2px,color:#f8fafc,rx:6,ry:6;
  classDef pilarAcoLeft fill:#182232,stroke:#4b83b4,stroke-width:2px,color:#e2e8f0,text-align:left,rx:6,ry:6;
  classDef pilarAcoCenter fill:#182232,stroke:#4b83b4,stroke-width:2px,color:#e2e8f0,text-align:center,rx:6,ry:6;
  classDef pilarBronze fill:#182232,stroke:#b08954,stroke-width:2px,color:#e2e8f0,text-align:left,rx:6,ry:6;
  classDef pilarBronzeCenter fill:#182232,stroke:#b08954,stroke-width:2px,color:#e2e8f0,text-align:center,rx:6,ry:6;
  classDef pilarSalvia fill:#182232,stroke:#4d8b76,stroke-width:2px,color:#e2e8f0,text-align:left,rx:6,ry:6;
  classDef decisao fill:#182232,stroke:#b08954,stroke-width:2px,color:#f8fafc,text-align:center;

  class TITULO master;
  class eventoInicial,acaoInterativa pilarAcoCenter;
  class servicoPrincipal pilarAcoLeft;
  class decisaoCondicional decisao;
  class despachoModulo pilarBronze;
  class bancoDados pilarSalvia;

  linkStyle default stroke:#94a3b8,stroke-width:2px;
  linkStyle 0 stroke:transparent,stroke-width:0px,opacity:0;
```

