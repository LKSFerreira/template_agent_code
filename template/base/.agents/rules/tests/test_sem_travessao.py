"""Impede a volta do travessão aos arquivos do repositório.

Use hífen (``-``) para separar duas coisas e dois-pontos (``:``) para mostrar ou
demonstrar algo. Regra em ``.agents/rules/code.md``, seção "Punctuation".
"""

import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
TRAVESSAO = chr(0x2014)  # pelo código: este arquivo não pode ter o próprio travessão


def _arquivos_do_repositorio() -> list[Path]:
    saida = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout
    return [RAIZ / nome for nome in saida.splitlines() if nome]


def test_nenhum_arquivo_versionado_tem_travessao() -> None:
    ocorrencias = []
    for arquivo in _arquivos_do_repositorio():
        if not arquivo.is_file():
            continue
        try:
            texto = arquivo.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for numero, linha in enumerate(texto.splitlines(), start=1):
            if TRAVESSAO in linha:
                ocorrencias.append(f"{arquivo.relative_to(RAIZ).as_posix()}:{numero}")
    assert not ocorrencias, (
        "Travessão encontrado; use hífen (-) ou dois-pontos (:):\n"
        + "\n".join(ocorrencias[:50])
    )
