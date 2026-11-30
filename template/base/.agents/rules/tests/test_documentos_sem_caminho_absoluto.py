"""Impede link com caminho absoluto do computador de quem escreveu nos documentos Markdown.

Um link ``file:///c:/Users/...`` só abre na máquina onde foi gerado e quebra no
servidor, no GitHub e em qualquer outro computador. Vale a regra de
``.agents/rules/code.md`` ("Paths in Documentation and Comments"). ``.agents/``
fica de fora porque as regras citam o formato proibido como exemplo.
"""

import re
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
PASTA_FORA_DA_REGRA = ".agents"

# Só link: texto corrido pode citar um caminho do PC (local de um segredo, saída de erro).
CAMINHO_ABSOLUTO = re.compile(r"file:///|\]\(\s*(?:[A-Za-z]:[\\/]|/home/|/Users/)")


def _documentos_versionados() -> list[Path]:
    saida = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "*.md"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout
    caminhos = [Path(linha) for linha in saida.splitlines() if linha]
    # Sem documentos o teste passaria em silêncio num ambiente incompleto.
    assert caminhos, "git ls-files não devolveu nenhum .md"
    return [caminho for caminho in caminhos if caminho.parts[0] != PASTA_FORA_DA_REGRA]


def test_documentos_markdown_sem_caminho_absoluto() -> None:
    ocorrencias = []
    for caminho in _documentos_versionados():
        arquivo = RAIZ / caminho
        if not arquivo.is_file():
            continue
        for numero, linha in enumerate(
            arquivo.read_text(encoding="utf-8").splitlines(), 1
        ):
            if CAMINHO_ABSOLUTO.search(linha):
                ocorrencias.append(f"{caminho.as_posix()}:{numero}")
    assert not ocorrencias, (
        "Caminho absoluto em documento (use caminho relativo, regra em code.md): "
        + ", ".join(ocorrencias)
    )
