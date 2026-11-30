# Template de Projeto de Negócio

Este ambiente foi inicializado a partir do template multiagente LKSFerreira no contexto **Negócio**.

## Como trabalhar

1. Leia `AGENTS.md`.
2. Use `.agents/rules/` como fonte de regras.
3. Use `.agents/skills/` para tarefas recorrentes.
4. Mantenha `ROADMAP.md` atualizado quando o escopo evoluir.

## Skills disponíveis

- `/init`: detecta stack e prepara a documentação inicial.
- `/sync`: retoma o contexto do repositório e confere divergências.
- `/plan`: elabora ou revisa o plano completo antes de codar.
- `/executar`: executa um plano aprovado, uma parte por vez, com evidências.
- `/organize-plans`: numera (`IP-NNNN`), nomeia, ordena e verifica os planos.
- `/decisao`: registra, substitui ou descarta decisões (`DEC-NNNN`) e gera índice e páginas por assunto.
- `/feat`: registra a conclusão de uma entrega e promove o plano.
- `/docker`: ajusta ou reconstrói a infraestrutura Docker.
- `/commit`: prepara commits atômicos e padronizados.
- `/pr`: gera texto de PR seguindo o template do repositório.
- `/diagram`: gera diagramas Mermaid em padrão executivo.

## Docker

Quando habilitado no `init.sh`, o projeto já recebe `.docker/compose.yaml`, Dockerfile e `.env.example`. Use:

```bash
bash dev.sh
bash dev.sh exec <comando>
```

Ajustes do ambiente (arquivos compose, serviço, URL, comando de seed) ficam em um `.env.dev`: copie o `.env.dev.example` e descomente só o que precisar.

## Documentação

- `ROADMAP.md`: próximos passos e decisões de produto.
- `HISTORY.md`: registros cronológicos de entregas.
- `.metadocs/implementation_plan/`: planos de implementação ativos. O `README.md` da pasta guarda a **fila** que define a ordem; o `ROADMAP.md` é só o mapa.
- `.metadocs/implemented/`: entregas concluídas e validadas.
- `.metadocs/decisoes/`: decisões do projeto (`DEC-NNNN`), organizadas por assunto e histórico em `encerradas/`. Regras em `.agents/rules/decisoes.md`; use `/decisao` para registrar ou alterar uma decisão.
