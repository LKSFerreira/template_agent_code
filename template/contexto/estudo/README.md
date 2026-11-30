# Template de Estudo

Este ambiente foi inicializado a partir do template multiagente LKSFerreira no contexto **Estudo**.

## Como estudar

1. Leia `AGENTS.md`.
2. Use `.agents/rules/` como fonte de regras.
3. Registre objetivos e progresso em `ROADMAP.md`.
4. Peça explicações de conceitos e trade-offs quando algo novo aparecer.

## Skills disponíveis

- `/init`: detecta stack e prepara a documentação inicial.
- `/sync`: retoma o contexto do repositório e o ponto de parada.
- `/plan`: planeja antes de praticar; o plano entra na fila de implementação.
- `/executar`: executa um plano aprovado, uma parte por vez, com evidências.
- `/organize-plans`: numera (`IP-NNNN`), nomeia, ordena e verifica os planos.
- `/feat`: registra uma conclusão ou experimento validado e promove o plano.
- `/docker`: ajusta ou reconstrói a infraestrutura Docker.
- `/commit`: prepara commits pequenos e rastreáveis.
- `/pr`: gera texto de PR com resumo didático do aprendizado.
- `/diagram`: gera diagramas Mermaid em padrão executivo.

## Docker

Quando habilitado no `init.sh`, o estudo já recebe `.docker/compose.yaml`, Dockerfile e `.env.example`. Use:

```bash
bash dev.sh
bash dev.sh exec <comando>
```

Ajustes do ambiente (arquivos compose, serviço, URL, comando de seed) ficam em um `.dev.env`: copie o `.dev.env.example` e descomente só o que precisar.

## Documentação

- `ROADMAP.md`: trilha de estudo, objetivos e próximos passos.
- `HISTORY.md`: linha do tempo do aprendizado.
- `.metadocs/implementation_plan/`: experimentos planejados. O `README.md` da pasta guarda a **fila** que define a ordem; o `ROADMAP.md` é só o mapa.
- `.metadocs/learning/`: `glossario.md` (termos já explicados) e `apostila/` (material de releitura, escrito por assunto depois das conversas). Método em `.agents/rules/ensino.md`.
- `.metadocs/implemented/`: experimentos concluídos e explicados.
