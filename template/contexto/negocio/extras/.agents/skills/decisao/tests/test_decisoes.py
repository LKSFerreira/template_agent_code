"""As decisões do projeto seguem a skill ``decisao`` e ``.agents/rules/decisoes.md``.

Uma decisão por arquivo ``DEC-NNNN_assunto.md``; as que valem em ``decisoes/``, as
substituídas e descartadas em ``decisoes/encerradas/``; decisão tomada não se edita
(substituição e descarte ligados dos dois lados); assuntos de uma lista fechada;
índice e páginas por assunto gerados por código.
"""

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "decisoes.py"


def _decisoes():
    especificacao = importlib.util.spec_from_file_location("decisoes", SCRIPT)
    modulo = importlib.util.module_from_spec(especificacao)
    especificacao.loader.exec_module(modulo)
    return modulo


def _escrever(pasta: Path, nome: str, **campos: str) -> None:
    """Grava uma decisão; a que não vale mais vai para ``encerradas/``."""
    valores = {
        "titulo": "Exemplo",
        "tipo": "[negocio]",
        "assuntos": "[arquitetura]",
        "status": "valendo",
        "decidido_em": "2026-11-06",
        "decidido_por": "Lucas Ferreira",
        "substitui": "[]",
        "substituido_por": "null",
        **campos,
    }
    corpo = campos.pop("corpo", "**Decisão:** exemplo.\n\n**Alternativas:** nenhuma.")
    destino = campos.pop("destino", None)
    if destino is None:
        destino = "encerradas" if valores["status"] != "valendo" else ""
    cabecalho = "\n".join(
        f"{chave}: {valor}"
        for chave, valor in valores.items()
        if chave not in {"corpo", "destino"}
    )
    pasta_final = pasta / destino if destino else pasta
    pasta_final.mkdir(parents=True, exist_ok=True)
    (pasta_final / nome).write_text(
        f"---\n{cabecalho}\n---\n\n# Exemplo\n\n{corpo}\n", encoding="utf-8"
    )


def _problemas(modulo, pasta: Path) -> list[str]:
    modulo.escrever_indice(pasta, etapas=[])
    return modulo.problemas(pasta, conferir_git=False, etapas=[])


def test_decisoes_do_projeto_seguem_as_regras() -> None:
    assert _decisoes().problemas() == []


def test_proximo_numero_conta_as_duas_pastas(tmp_path: Path) -> None:
    modulo = _decisoes()
    _escrever(tmp_path, "DEC-0007_banco_relacional.md")
    _escrever(
        tmp_path,
        "DEC-0009_decisao_antiga.md",
        status="substituida",
        substituido_por="DEC-0007",
    )
    assert modulo.proximo_numero(tmp_path) == 10


def test_substituicao_ligada_dos_dois_lados_vai_para_o_historico(
    tmp_path: Path,
) -> None:
    modulo = _decisoes()
    _escrever(
        tmp_path,
        "DEC-0007_cache_em_memoria.md",
        titulo="Cache em memória",
        status="substituida",
        substituido_por="DEC-0015",
    )
    _escrever(
        tmp_path,
        "DEC-0015_cache_distribuido.md",
        titulo="Cache distribuído",
        substitui="[DEC-0007]",
    )
    assert _problemas(modulo, tmp_path) == []
    indice = (tmp_path / "README.md").read_text(encoding="utf-8")
    valendo, historico = indice.split("## Histórico", 1)
    assert "Cache distribuído" in valendo and "Cache em memória" not in valendo
    assert (
        "[DEC-0007](encerradas/DEC-0007_cache_em_memoria.md) Cache em memória: "
        "substituída pela DEC-0015" in historico
    )


def test_substituicao_de_um_lado_so_e_recusada(tmp_path: Path) -> None:
    modulo = _decisoes()
    _escrever(tmp_path, "DEC-0007_cache_em_memoria.md")
    _escrever(tmp_path, "DEC-0015_cache_distribuido.md", substitui="[DEC-0007]")
    assert any(
        "precisa de status substituida" in p for p in _problemas(modulo, tmp_path)
    )


def test_cada_decisao_fica_na_pasta_do_seu_status(tmp_path: Path) -> None:
    """A que vale nunca mora em encerradas/, e a que não vale nunca fica fora dela."""
    modulo = _decisoes()
    _escrever(tmp_path, "DEC-0001_vale_mas_encerrada.md", destino="encerradas")
    _escrever(
        tmp_path,
        "DEC-0002_substituida_fora.md",
        status="substituida",
        substituido_por="DEC-0003",
        destino="",
    )
    _escrever(tmp_path, "DEC-0003_substituta.md", substitui="[DEC-0002]")
    problemas = _problemas(modulo, tmp_path)
    assert any(
        "DEC-0001_vale_mas_encerrada.md: valendo, mas está em encerradas/" in p
        for p in problemas
    )
    assert any(
        "DEC-0002_substituida_fora.md: substituida, mas está fora de encerradas/" in p
        for p in problemas
    )


def test_descartada_exige_o_motivo(tmp_path: Path) -> None:
    modulo = _decisoes()
    _escrever(tmp_path, "DEC-0001_exemplo.md", status="descartada")
    assert any("sem a seção ## Descarte" in p for p in _problemas(modulo, tmp_path))
    _escrever(
        tmp_path,
        "DEC-0001_exemplo.md",
        status="descartada",
        corpo="**Decisão:** exemplo.\n\n## Descarte\n\n06/11/2026: não se aplica mais.",
    )
    assert _problemas(modulo, tmp_path) == []


def test_tipo_status_e_nome_invalidos_sao_recusados(tmp_path: Path) -> None:
    modulo = _decisoes()
    _escrever(
        tmp_path,
        "DEC-0001_exemplo.md",
        tipo="[financeiro]",
        status="proposta",
        destino="",
    )
    _escrever(tmp_path, "ADR-0002_formato_antigo.md")
    problemas = _problemas(modulo, tmp_path)
    assert any("tipo deve ser" in p for p in problemas)
    assert any("status deve ser" in p for p in problemas)
    assert any("nome fora do padrão" in p for p in problemas)


def test_assunto_e_da_lista_fechada_e_obrigatorio_na_que_vale(tmp_path: Path) -> None:
    modulo = _decisoes()
    _escrever(tmp_path, "DEC-0001_sem_assunto.md", assuntos="[]")
    _escrever(tmp_path, "DEC-0002_assunto_inventado.md", assuntos="[desconhecido]")
    _escrever(
        tmp_path,
        "DEC-0003_assuntos_demais.md",
        assuntos="[arquitetura, banco, api, seguranca]",
    )
    problemas = _problemas(modulo, tmp_path)
    assert any(
        "DEC-0001_sem_assunto.md: falta o campo assuntos" in p for p in problemas
    )
    assert any(
        "DEC-0002_assunto_inventado.md: assunto fora da lista: desconhecido" in p
        for p in problemas
    )
    assert any(
        "DEC-0003_assuntos_demais.md: no máximo três assuntos" in p for p in problemas
    )


def test_pagina_do_assunto_traz_o_texto_das_decisoes_que_valem(tmp_path: Path) -> None:
    modulo = _decisoes()
    _escrever(
        tmp_path,
        "DEC-0001_ordenacao_portugues.md",
        titulo="Ordenação em português",
        assuntos="[banco, api]",
        corpo="**Decisão:** usar collation ICU em português.\n\n**Alternativas:** nenhuma.",
    )
    _escrever(
        tmp_path,
        "DEC-0002_banco_antigo.md",
        titulo="Banco antigo",
        assuntos="[banco]",
        status="substituida",
        substituido_por="DEC-0003",
    )
    _escrever(
        tmp_path,
        "DEC-0003_banco_novo.md",
        titulo="Banco novo",
        assuntos="[banco]",
        substitui="[DEC-0002]",
    )
    assert _problemas(modulo, tmp_path) == []
    banco = (tmp_path / "assuntos" / "banco.md").read_text(encoding="utf-8")
    api = (tmp_path / "assuntos" / "api.md").read_text(encoding="utf-8")
    assert "## DEC-0001 · Ordenação em português" in banco
    assert "usar collation ICU em português." in banco
    assert "nenhuma." not in banco, "a página traz a decisão, não as alternativas"
    assert "também em: api" in banco
    assert "## DEC-0001 · Ordenação em português" in api
    assert "Banco novo" in banco and "Banco antigo" not in banco
    assert not (tmp_path / "assuntos" / "interface.md").exists()
    indice = (tmp_path / "README.md").read_text(encoding="utf-8")
    assert "- [Banco de dados](assuntos/banco.md) · 2 decisões" in indice


def test_pagina_de_assunto_editada_ou_velha_e_recusada(tmp_path: Path) -> None:
    modulo = _decisoes()
    _escrever(tmp_path, "DEC-0001_exemplo.md", assuntos="[interface]")
    modulo.escrever_indice(tmp_path, etapas=[])
    (tmp_path / "assuntos" / "interface.md").write_text(
        "# Interface\n\nEditado à mão.\n", encoding="utf-8"
    )
    (tmp_path / "assuntos" / "obsoleto.md").write_text("# Obsoleto\n", encoding="utf-8")
    problemas = modulo.problemas(tmp_path, conferir_git=False, etapas=[])
    assert any("páginas de assunto desatualizadas" in p for p in problemas)
    modulo.escrever_indice(tmp_path, etapas=[])
    assert not (tmp_path / "assuntos" / "obsoleto.md").exists()
    assert modulo.problemas(tmp_path, conferir_git=False, etapas=[]) == []


def test_decisao_mista_aparece_nos_dois_tipos_do_indice(tmp_path: Path) -> None:
    modulo = _decisoes()
    _escrever(
        tmp_path,
        "DEC-0003_retencao_temporaria.md",
        titulo="Retenção temporária",
        tipo="[arquitetura, negocio]",
    )
    assert _problemas(modulo, tmp_path) == []
    indice = (tmp_path / "README.md").read_text(encoding="utf-8")
    assert indice.count("Retenção temporária") == 2
    assert "(também: arquitetura)" in indice


def test_indice_editado_a_mao_e_recusado(tmp_path: Path) -> None:
    modulo = _decisoes()
    _escrever(tmp_path, "DEC-0001_exemplo.md")
    modulo.escrever_indice(tmp_path, etapas=[])
    (tmp_path / "README.md").write_text(
        "# Decisões\n\nEditado à mão.\n", encoding="utf-8"
    )
    assert any(
        "índice desatualizado" in p
        for p in modulo.problemas(tmp_path, conferir_git=False, etapas=[])
    )


def test_so_status_substituta_assuntos_e_descarte_podem_mudar_depois_de_decidida() -> (
    None
):
    modulo = _decisoes()
    original = (
        "---\nstatus: valendo\nsubstituido_por: null\n---\n\n**Decisão:** 7 dias.\n"
    )
    substituida = "---\nstatus: substituida\nsubstituido_por: DEC-0015\n---\n\n**Decisão:** 7 dias.\n"
    classificada = original.replace("---\nstatus", "---\nassuntos: [api]\nstatus")
    descartada = original.replace("valendo", "descartada") + "\n## Descarte\n\nCaiu.\n"
    editada = original.replace("7 dias", "30 dias")
    normal = modulo._sem_partes_que_mudam
    assert (
        normal(original)
        == normal(substituida)
        == normal(classificada)
        == normal(descartada)
    )
    assert normal(original) != normal(editada)


PLANO_COM_ETAPAS = """# Plano com etapas de exemplo

## Progresso

| Ordem | Etapa | Nome | Situação | Plano da etapa | Começou | Terminou | Prova |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | Base da API | ✅ concluída | Feita direto neste plano | 2026-11-08 | 2026-11-08 | Commit |
| 2 | 2 | Autenticação | ⬜ não iniciada | - | - | - | - |

## 6. Mapa das etapas

| Ordem | Etapa | Nome | Assuntos | Depende de |
| --- | --- | --- | --- | --- |
| 1 | 1 | Base da API | api | - |
| 2 | 2 | Autenticação | seguranca, api | 1 |
"""


def test_pagina_do_assunto_traz_as_etapas_do_plano(tmp_path: Path) -> None:
    modulo = _decisoes()
    plano = tmp_path / "IP-9000_plano_principal.md"
    plano.write_text(PLANO_COM_ETAPAS, encoding="utf-8")
    etapas = modulo.etapas_do_plano_principal(plano)
    assert [(e.numero, e.assuntos, e.situacao) for e in etapas] == [
        ("1", ("api",), "✅ concluída"),
        ("2", ("seguranca", "api"), "⬜ não iniciada"),
    ]
    pasta = tmp_path / "decisoes"
    _escrever(pasta, "DEC-0001_exemplo.md", assuntos="[api]")
    modulo.escrever_indice(pasta, etapas)
    assert modulo.problemas(pasta, conferir_git=False, etapas=etapas) == []
    api = (pasta / "assuntos" / "api.md").read_text(encoding="utf-8")
    assert "## Etapas do plano neste assunto" in api
    assert "| 1 | 1 | Base da API | ✅ concluída | - |" in api
    assert "| 2 | 2 | Autenticação | ⬜ não iniciada | - |" in api
    seguranca = (pasta / "assuntos" / "seguranca.md").read_text(encoding="utf-8")
    assert "Autenticação" in seguranca


def test_etapa_sem_assunto_ou_com_assunto_fora_da_lista_e_recusada(
    tmp_path: Path,
) -> None:
    modulo = _decisoes()
    plano = tmp_path / "IP-9000_plano_principal.md"
    plano.write_text(
        PLANO_COM_ETAPAS.replace("| seguranca, api |", "| inventado |").replace(
            "| 1 | 1 | Base da API | api |",
            "| 1 | 1 | Base da API |  |",
        ),
        encoding="utf-8",
    )
    problemas = modulo.problemas_das_etapas(modulo.etapas_do_plano_principal(plano))
    assert any("etapa 1: a coluna Assuntos precisa" in p for p in problemas)
    assert any("etapa 2: assunto fora da lista: inventado" in p for p in problemas)


def _pasta_com_cadeia(tmp_path: Path) -> Path:
    _escrever(
        tmp_path,
        "DEC-0001_primeira.md",
        status="substituida",
        substituido_por="DEC-0002",
    )
    _escrever(
        tmp_path,
        "DEC-0002_segunda.md",
        status="substituida",
        substitui="[DEC-0001]",
        substituido_por="DEC-0003",
    )
    _escrever(tmp_path, "DEC-0003_terceira.md", substitui="[DEC-0002]")
    return tmp_path


def _mapa(modulo, pasta: Path) -> dict:
    return {d.numero: d for d in (modulo.ler(a) for a in modulo.arquivos(pasta)) if d}


def test_citacao_de_decisao_encerrada_segue_a_cadeia_ate_a_que_vale(
    tmp_path: Path,
) -> None:
    modulo = _decisoes()
    decisoes = _mapa(modulo, _pasta_com_cadeia(tmp_path))
    assert modulo._vigente(1, decisoes).codigo == "DEC-0003"
    nova = modulo._troca_na_linha("A regra (DEC-0001) e a outra (DEC-0002).", decisoes)
    assert nova == "A regra (DEC-0003) e a outra (DEC-0003)."


def test_citacao_pelo_arquivo_troca_o_nome_do_arquivo(tmp_path: Path) -> None:
    modulo = _decisoes()
    decisoes = _mapa(modulo, _pasta_com_cadeia(tmp_path))
    nova = modulo._troca_na_linha(
        "- decisoes/encerradas/DEC-0001_primeira.md", decisoes
    )
    assert nova == "- decisoes/DEC-0003_terceira.md"


def test_duas_citacoes_que_viram_a_mesma_decisao_ficam_com_uma(
    tmp_path: Path,
) -> None:
    modulo = _decisoes()
    decisoes = _mapa(modulo, _pasta_com_cadeia(tmp_path))
    assert modulo._troca_na_linha("DEC-0001 e DEC-0002", decisoes) == "DEC-0003"


def test_linha_que_conta_a_troca_mantem_a_citacao_antiga(tmp_path: Path) -> None:
    modulo = _decisoes()
    decisoes = _mapa(modulo, _pasta_com_cadeia(tmp_path))
    linha = "A DEC-0003 substitui a DEC-0002 e vale a DEC-0001."
    assert modulo._troca_na_linha(linha, decisoes) == (
        "A DEC-0003 substitui a DEC-0002 e vale a DEC-0003."
    )


def test_verificar_recusa_citacao_de_decisao_encerrada(
    tmp_path: Path, monkeypatch
) -> None:
    modulo = _decisoes()
    _escrever(tmp_path, "DEC-0001_exemplo.md")
    decisao = modulo.ler(tmp_path / "DEC-0001_exemplo.md")
    citacao = modulo.Citacao("documento_vivo.md", 7, "a regra antiga", decisao)
    monkeypatch.setattr(modulo, "citacoes_de_encerradas", lambda pasta: ([citacao], {}))
    problemas = modulo.problemas(conferir_git=False)
    assert any(
        p.startswith("documento_vivo.md:7: cita decisão encerrada") for p in problemas
    )


def test_a_troca_avisa_quando_mexe_em_codigo(tmp_path: Path, monkeypatch) -> None:
    modulo = _decisoes()
    _escrever(tmp_path, "DEC-0001_exemplo.md")
    decisao = modulo.ler(tmp_path / "DEC-0001_exemplo.md")
    citacoes = [
        modulo.Citacao("src/servico.py", 3, "comentário", decisao),
        modulo.Citacao("tests/unit/test_servico.py", 1, "comentário", decisao),
        modulo.Citacao(".metadocs/documento.md", 9, "texto", decisao),
    ]
    monkeypatch.setattr(modulo, "citacoes_de_encerradas", lambda pasta: (citacoes, {}))
    assert modulo.codigo_que_a_troca_muda() == [
        "src/servico.py",
        "tests/unit/test_servico.py",
    ]
    assert "testes unitários" in modulo.AVISO_DO_CODIGO_TROCADO
