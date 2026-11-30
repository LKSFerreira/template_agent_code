"""Protege o padrão RST de exemplos nas docstrings Python do projeto."""

import ast
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
DIRETIVA_EXEMPLO = re.compile(r"\.\. code-block::")
ROTULO_NEGRITO = re.compile(r"^\s*\*\*[^\n]+:\*\*\s*$", re.MULTILINE)
PASTAS_DE_CODIGO_FORA_DE_SRC = tuple(
    sorted(
        caminho.relative_to(RAIZ).as_posix()
        for padrao in (
            ".agents/skills/*/scripts",
            ".agents/skills/*/tests",
            ".agents/rules/tests",
            ".docker/tests",
        )
        for caminho in RAIZ.glob(padrao)
        if caminho.is_dir()
    )
)


def test_docstrings_nao_usam_diretiva_antiga_nem_rotulo_em_negrito() -> None:
    violacoes = []
    for diretorio in (
        "src",
        "app",
        "scripts",
        "migrations",
        "tests",
        *PASTAS_DE_CODIGO_FORA_DE_SRC,
    ):
        caminho = RAIZ / diretorio
        if not caminho.is_dir():
            continue
        for arquivo in caminho.rglob("*.py"):
            if "__pycache__" in arquivo.parts:
                continue
            arvore = ast.parse(arquivo.read_bytes(), filename=str(arquivo))
            for no in ast.walk(arvore):
                if not isinstance(
                    no,
                    (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef),
                ):
                    continue
                docstring = ast.get_docstring(no, clean=False)
                if docstring and (
                    DIRETIVA_EXEMPLO.search(docstring)
                    or ROTULO_NEGRITO.search(docstring)
                ):
                    violacoes.append(f"{arquivo.relative_to(RAIZ)}:{no.body[0].lineno}")
    assert violacoes == []
