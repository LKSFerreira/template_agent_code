# Exemplo: fluxo de requisição autenticada

Exemplo de aplicação do padrão executivo a um fluxo genérico: uma requisição chega, é autenticada, validada, gravada e notificada. Troque os textos e os IDs pelo fluxo real, mantendo a estrutura.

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
  TITULO["<div style='text-align:center;white-space:nowrap;padding:10px 24px;'><b>REQUISIÇÃO AUTENTICADA: VALIDAÇÃO, GRAVAÇÃO E NOTIFICAÇÃO</b></div>"]

  requisicaoEntrada(["<div style='text-align:center;white-space:nowrap;padding:10px 18px;'><b>REQUISIÇÃO DE ENTRADA</b><hr/>Chamada recebida pela API<br/>Token enviado no cabeçalho</div>"])

  consultaSessao[("<div style='text-align:left;white-space:nowrap;padding:10px 18px;'><b>CONSULTA DE SESSÃO</b><hr/>Busca do usuário pelo token<br/>Leitura do perfil de acesso</div>")]

  condicaoSessao{"<div style='text-align:center;white-space:nowrap;padding:10px 14px;'><b>SESSÃO<br/>VÁLIDA?</b></div>"}

  respostaNegada["<div style='text-align:left;white-space:nowrap;padding:10px 18px;'><b>ACESSO NEGADO</b><hr/>Resposta 401 ao cliente<br/>Tentativa registrada em log</div>"]

  validacaoDados["<div style='text-align:left;white-space:nowrap;padding:10px 18px;'><b>VALIDAÇÃO DOS DADOS</b><hr/>Campos obrigatórios e formatos<br/>Regras de negócio do domínio</div>"]

  condicaoDados{"<div style='text-align:center;white-space:nowrap;padding:10px 14px;'><b>DADOS<br/>CONSISTENTES?</b></div>"}

  respostaInvalida["<div style='text-align:left;white-space:nowrap;padding:10px 18px;'><b>REJEIÇÃO DA REQUISIÇÃO</b><hr/>Resposta 422 com os campos inválidos<br/>Nada é gravado</div>"]

  gravacaoAtomica[("<div style='text-align:left;white-space:nowrap;padding:10px 18px;'><b>GRAVAÇÃO ATÔMICA</b><hr/>• Registro principal<br/>• Histórico de alteração<br/>• Commit único</div>")]

  notificacaoAssincrona[["<div style='text-align:left;white-space:nowrap;padding:10px 18px;'><b>NOTIFICAÇÃO ASSÍNCRONA</b><hr/>• Mensagem enfileirada<br/>• Reenvio em caso de falha</div>"]]

  operacaoConcluida(["<div style='text-align:center;white-space:nowrap;padding:10px 18px;'><b>OPERAÇÃO CONCLUÍDA</b><hr/>Resposta 201 ao cliente</div>"])

  TITULO ~~~ requisicaoEntrada
  requisicaoEntrada --> consultaSessao
  consultaSessao --> condicaoSessao
  condicaoSessao -->|&nbsp;NÃO&nbsp;| respostaNegada
  condicaoSessao -->|&nbsp;SIM&nbsp;| validacaoDados

  validacaoDados --> condicaoDados
  condicaoDados -->|&nbsp;NÃO&nbsp;| respostaInvalida
  condicaoDados -->|&nbsp;SIM&nbsp;| gravacaoAtomica

  gravacaoAtomica --> notificacaoAssincrona
  notificacaoAssincrona --> operacaoConcluida

  classDef master fill:#0f172a,stroke:#cbd5e1,stroke-width:2px,color:#f8fafc,rx:6,ry:6;
  classDef pilarAcoLeft fill:#182232,stroke:#4b83b4,stroke-width:2px,color:#e2e8f0,text-align:left,rx:6,ry:6;
  classDef pilarAcoCenter fill:#182232,stroke:#4b83b4,stroke-width:2px,color:#e2e8f0,text-align:center,rx:6,ry:6;
  classDef pilarBronze fill:#182232,stroke:#b08954,stroke-width:2px,color:#e2e8f0,text-align:left,rx:6,ry:6;
  classDef pilarSalvia fill:#182232,stroke:#4d8b76,stroke-width:2px,color:#e2e8f0,text-align:left,rx:6,ry:6;
  classDef decisao fill:#182232,stroke:#b08954,stroke-width:2px,color:#f8fafc,text-align:center;

  class TITULO master;
  class requisicaoEntrada,operacaoConcluida pilarAcoCenter;
  class validacaoDados pilarAcoLeft;
  class consultaSessao,gravacaoAtomica pilarSalvia;
  class condicaoSessao,condicaoDados decisao;
  class respostaNegada,respostaInvalida,notificacaoAssincrona pilarBronze;

  linkStyle default stroke:#94a3b8,stroke-width:2px;
  linkStyle 0 stroke:transparent,stroke-width:0px,opacity:0;
```
