"""O comando que atualiza o "Onde paramos" e o Diário de uma vez (regra 7)."""

import importlib.util
from datetime import date
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "onde_paramos.py"
especificacao = importlib.util.spec_from_file_location("onde_paramos", SCRIPT)
onde_paramos = importlib.util.module_from_spec(especificacao)
especificacao.loader.exec_module(onde_paramos)

PLANO = """# Plano com etapas

## 1. Progresso

### Onde paramos

Atualizado em 2026-11-29: a Parte 2 está feita.

- **Situação do plano:** `em_execucao`.
- **Em andamento:** a etapa 2: a Parte 2 feita.
  - **Etapa 1**: concluída em 29/11/2026.
- **Próximo passo exato:** a Parte 3.
- **Bloqueios:** nenhum.
- **Esperando resposta:** nenhum.

### Outra seção

Texto.

## 14. Diário de execução

Uma entrada por sessão, a mais nova em cima.

- **2026-11-29** · Etapa 2, Parte 2 · a Parte 2 feita.
"""
DIA = date(2026, 11, 30)


def test_muda_a_data_os_campos_pedidos_e_poe_o_diario_no_topo() -> None:
    novo = onde_paramos.atualizar(
        PLANO,
        data=DIA,
        situacao="a Parte 3 está feita.",
        diario="Etapa 2, Parte 3 · a Parte 3 feita.",
        campos={
            "proximo_passo": "o commit da Parte 3.",
            "em_andamento": "a etapa 2: a Parte 3 feita.",
        },
    )

    assert "Atualizado em 2026-11-30: a Parte 3 está feita." in novo
    assert "- **Próximo passo exato:** o commit da Parte 3." in novo
    assert "- **Em andamento:** a etapa 2: a Parte 3 feita.\n  - **Etapa 1**" in novo
    assert "- **Bloqueios:** nenhum." in novo
    assert "- **Esperando resposta:** nenhum." in novo
    assert novo.index("- **2026-11-30** · Etapa 2, Parte 3") < novo.index(
        "- **2026-11-29** · Etapa 2, Parte 2"
    )


def test_sem_situacao_so_a_data_muda_na_frase() -> None:
    novo = onde_paramos.atualizar(
        PLANO, data=DIA, diario="Etapa 2 · revisão.", campos={"proximo_passo": "x."}
    )
    assert "Atualizado em 2026-11-30: a Parte 2 está feita." in novo


def test_converte_crlf_para_lf() -> None:
    novo = onde_paramos.atualizar(
        PLANO.replace("\n", "\r\n"),
        data=DIA,
        diario="Etapa 2 · revisão.",
        campos={"proximo_passo": "x."},
    )
    assert "\r" not in novo


@pytest.mark.parametrize(
    ("pedido", "mensagem"),
    [
        ({"diario": "sem o separador"}, "formato"),
        ({"diario": "Etapa 2 · duas\nlinhas"}, "quebra de linha"),
        ({"diario": "Etapa 2 · ok.", "campos": {"proximo_passo": "   "}}, "vazio"),
        ({"diario": "Etapa 2 · ok.", "campos": {"inventado": "x"}}, "desconhecido"),
        ({"diario": "Etapa 2 · ok.", "data": date(2026, 11, 28)}, "anterior"),
        (
            {
                "diario": "Etapa 2, Parte 2 · a Parte 2 feita.",
                "data": date(2026, 11, 29),
            },
            "já está no topo",
        ),
    ],
)
def test_recusa_o_pedido_ambiguo_sem_mudar_nada(pedido, mensagem) -> None:
    argumentos = {"data": DIA, "campos": {"proximo_passo": "x."}, **pedido}
    with pytest.raises(onde_paramos.PedidoRecusadoError, match=mensagem):
        onde_paramos.atualizar(PLANO, **argumentos)


def test_recusa_campo_repetido_ou_ausente() -> None:
    repetido = PLANO.replace(
        "- **Bloqueios:** nenhum.", "- **Bloqueios:** nenhum.\n- **Bloqueios:** outro."
    )
    with pytest.raises(onde_paramos.PedidoRecusadoError, match="achei 2"):
        onde_paramos.atualizar(
            repetido, data=DIA, diario="Etapa 2 · ok.", campos={"bloqueios": "x."}
        )
    sem_campo = PLANO.replace("- **Bloqueios:** nenhum.\n", "")
    with pytest.raises(onde_paramos.PedidoRecusadoError, match="achei 0"):
        onde_paramos.atualizar(
            sem_campo, data=DIA, diario="Etapa 2 · ok.", campos={"bloqueios": "x."}
        )


def test_o_comando_desfaz_a_gravacao_que_cria_problema(tmp_path, capsys) -> None:
    arquivo = tmp_path / "plano.md"
    arquivo.write_bytes(PLANO.encode("utf-8"))

    def verificar(caminho):
        return ["problema novo"] if "2026-11-30" in caminho.read_text("utf-8") else []

    saida = onde_paramos.executar(
        [
            "--arquivo",
            str(arquivo),
            "--data",
            "2026-11-30",
            "--diario",
            "Etapa 2 · ok.",
            "--proximo-passo",
            "x.",
        ],
        arquivo,
        verificar,
    )

    assert saida == 1
    assert arquivo.read_bytes().decode("utf-8") == PLANO
    assert "voltou como era" in capsys.readouterr().out


def test_o_comando_exige_o_proximo_passo(tmp_path) -> None:
    arquivo = tmp_path / "plano.md"
    arquivo.write_bytes(PLANO.encode("utf-8"))
    with pytest.raises(SystemExit):
        onde_paramos.executar(["--diario", "Etapa 2 · ok."], arquivo, lambda _: [])
