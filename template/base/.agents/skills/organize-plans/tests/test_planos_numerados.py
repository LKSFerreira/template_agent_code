"""Os planos de implementação seguem a skill ``organize-plans``.

Nome ``IP-NNNN_assunto.md`` sem código de letra e número, número único, status
válido para a pasta, cada plano pendente uma vez na fila, com o nível de
dificuldade no cabeçalho igual ao da coluna da fila, nenhum link quebrado
para ``implementation_plan/`` ou ``implemented/`` e, no plano com etapas, o
painel ``## Progresso`` coerente com o desenho, com o plano de cada etapa e com o
Diário de execução.
"""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "planos.py"


def _planos():
    especificacao = importlib.util.spec_from_file_location("planos", SCRIPT)
    modulo = importlib.util.module_from_spec(especificacao)
    especificacao.loader.exec_module(modulo)
    return modulo


def test_planos_seguem_numeracao_nomes_status_e_fila() -> None:
    assert _planos().problemas() == []


def test_proximo_numero_nunca_reutiliza() -> None:
    planos = _planos()
    usados = [
        n
        for n in (planos.numero(arquivo) for arquivo in planos.planos())
        if n is not None
    ]
    assert (
        planos.proximo_numero()
        == max([*usados, *planos.numeros_descartados()], default=0) + 1
    )


def test_numero_descartado_conta_mesmo_sem_arquivo(tmp_path, monkeypatch) -> None:
    """Plano descartado é removido; o número dele, na fila, ainda bloqueia a reutilização."""
    planos = _planos()
    fila = tmp_path / "README.md"
    fila.write_text(
        "## Fila de implementação\n\n## Descartados\n\n"
        "- IP-9998 exemplo: motivo. Removido no commit abc1234.\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(planos, "FILA", fila)
    assert planos.numeros_descartados() == [9998]
    assert planos.proximo_numero() == 9999


PLANO_COM_ETAPAS = """---
titulo: Exemplo com etapas
tipo: plano
status: em_execucao
---

# Exemplo com etapas

## Progresso

### Onde paramos

Atualizado em 2026-11-07.

| Ordem | Etapa | Nome | Situação | Plano da etapa | Começou | Terminou | Prova |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | Primeira | ✅ concluída | Feita direto neste plano | 2026-11-06 | 2026-11-07 | Commit `abc1234` |
| 2 | 2 | Segunda | 🔄 em execução | [IP-9001](IP-9001_segunda.md) | 2026-11-07 | - | - |

## 6. Mapa das etapas

| Ordem | Etapa | Nome | Depende de |
| --- | --- | --- | --- |
| 1 | 1 | Primeira | - |
| 2 | 2 | Segunda | 1 |

## 14. Diário de execução

- **2026-11-07** · Etapa 2 · Começou.
- **2026-11-06** · Etapa 1 · Começou.
"""


def _escrever_plano_com_etapas(pasta: Path, texto: str, status_da_etapa: str) -> Path:
    (pasta / "IP-9001_segunda.md").write_text(
        f"---\ntitulo: Segunda\ntipo: plano\nstatus: {status_da_etapa}\n---\n",
        encoding="utf-8",
    )
    plano = pasta / "IP-9000_exemplo.md"
    plano.write_text(texto, encoding="utf-8")
    return plano


def test_painel_de_progresso_coerente_passa(tmp_path) -> None:
    plano = _escrever_plano_com_etapas(tmp_path, PLANO_COM_ETAPAS, "em_execucao")
    assert _planos().problemas_do_progresso(plano) == []


def test_plano_sem_painel_de_progresso_nao_e_conferido(tmp_path) -> None:
    plano = tmp_path / "IP-9002_sem_etapas.md"
    plano.write_text("---\nstatus: proposto\n---\n\n# Sem etapas\n", encoding="utf-8")
    assert _planos().problemas_do_progresso(plano) == []


@pytest.mark.parametrize(
    ("trecho", "troca", "problema_esperado"),
    [
        ("🔄 em execução", "🔄 andando", "situação fora da lista"),
        (
            "| 2026-11-07 | Commit `abc1234` |",
            "| 2026-11-07 | - |",
            "concluída sem a prova",
        ),
        (
            "| 2026-11-06 | 2026-11-07 | Commit",
            "| 2026-11-06 | - | Commit",
            "concluída sem a data em Terminou",
        ),
        (
            "| [IP-9001](IP-9001_segunda.md) | 2026-11-07 |",
            "| [IP-9001](IP-9001_segunda.md) | - |",
            "em execução sem a data em Começou",
        ),
        ("| 2 | Segunda | 1 |", "| 2 | Outra | 1 |", "nome diferente"),
        ("| 2 | 2 | Segunda | 1 |\n", "", "do Progresso falta no desenho"),
        ("IP-9001_segunda.md)", "IP-9009_inexistente.md)", "plano que não existe"),
        ("Atualizado em 2026-11-07", "Atualizado em 2026-11-06", "mesma data"),
        ("- **2026-11-07** · Etapa 2 · Começou.\n", "", "mesma data"),
    ],
)
def test_painel_de_progresso_recusa_incoerencia(
    tmp_path, trecho: str, troca: str, problema_esperado: str
) -> None:
    assert trecho in PLANO_COM_ETAPAS
    plano = _escrever_plano_com_etapas(
        tmp_path, PLANO_COM_ETAPAS.replace(trecho, troca), "em_execucao"
    )
    problemas = _planos().problemas_do_progresso(plano)
    assert any(problema_esperado in problema for problema in problemas), problemas


def test_etapa_concluida_exige_plano_da_etapa_implementado(tmp_path) -> None:
    texto = PLANO_COM_ETAPAS.replace(
        "| 🔄 em execução | [IP-9001](IP-9001_segunda.md) | 2026-11-07 | - | - |",
        "| ✅ concluída | [IP-9001](IP-9001_segunda.md) | 2026-11-07 | 2026-11-07 | Commit `def5678` |",
    )
    assert texto != PLANO_COM_ETAPAS
    planos = _planos()
    em_execucao = _escrever_plano_com_etapas(tmp_path, texto, "em_execucao")
    assert any(
        "está concluída, mas" in p for p in planos.problemas_do_progresso(em_execucao)
    )
    implementado = _escrever_plano_com_etapas(tmp_path, texto, "implementado")
    assert planos.problemas_do_progresso(implementado) == []


def test_plano_implementado_exige_todas_as_etapas_concluidas(tmp_path) -> None:
    texto = PLANO_COM_ETAPAS.replace("status: em_execucao", "status: implementado")
    plano = _escrever_plano_com_etapas(tmp_path, texto, "em_execucao")
    problemas = _planos().problemas_do_progresso(plano)
    assert any("etapa ainda não concluída" in problema for problema in problemas)


def test_ordem_fora_da_sequencia_e_recusada(tmp_path) -> None:
    texto = PLANO_COM_ETAPAS.replace(
        "| 2 | 2 | Segunda | 🔄 em execução", "| 3 | 2 | Segunda | 🔄 em execução"
    )
    plano = _escrever_plano_com_etapas(tmp_path, texto, "em_execucao")
    assert any(
        "coluna Ordem do Progresso" in problema
        for problema in _planos().problemas_do_progresso(plano)
    )


def test_ordem_diferente_no_desenho_e_recusada(tmp_path) -> None:
    texto = PLANO_COM_ETAPAS.replace(
        "| 2 | 2 | Segunda | 1 |", "| 1 | 2 | Segunda | 1 |"
    )
    plano = _escrever_plano_com_etapas(tmp_path, texto, "em_execucao")
    assert any(
        "Ordem diferente no Progresso e no desenho" in problema
        for problema in _planos().problemas_do_progresso(plano)
    )
