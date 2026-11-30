"""Impede a volta de códigos de planejamento (letra e número) ao código.

Códigos de onda/etapa/pacote numeram trabalho em planos e não dizem nada a quem lê o
código. O teste verifica nomes de arquivo e pasta, símbolos definidos, valores de
texto, docstrings e comentários nas pastas de código existentes e nos scripts/testes
de ``.agents/`` e ``.docker/``. Quando houver pasta ``migrations/``, verifica também se
as revisões do Alembic têm nome descritivo em vez de hash hexadecimal.
"""

import ast
import io
import re
import tokenize
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[3]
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
PASTAS = (
    "src",
    "app",
    "tests",
    "scripts",
    "migrations",
    *PASTAS_DE_CODIGO_FORA_DE_SRC,
)
EXTENSOES_TEXTO = {".sh", ".md", ".toml", ".yaml", ".yml", ".sql"}

REVISAO_HEXADECIMAL = re.compile(r"^[0-9a-f]{12}$")

CODIGO_EM_NOME_CAMEL = re.compile(
    r"[a-z](?:H[0-7]|PR[0-9]|Pr[0-9]|S[01]|Ach[0-9]+)(?:[A-Z_]|$)"
)
CODIGO_EM_NOME_SNAKE = re.compile(
    r"(?:^|_)(?:h[0-7]|pr[0-9]|s[01]|onda_?[0-9]+|ach[0-9]+)(?:_|$)", re.IGNORECASE
)
CODIGO_EM_VALOR = re.compile(
    r"(?<![A-Za-z0-9</])(?:[Hh][0-7]|PR[0-9]|pr[0-9])[_:\-]"
    r"|\[[A-Z_]*H[0-7]\]"
    r"|\bH[0-7]\b"
    r"|(?<![A-Za-z0-9])(?:ach[0-9]+|onda_?[0-9]|s[01](?:[-_:]|$))"
)
CODIGO_EM_TEXTO = re.compile(
    r"\b(?:H[0-7]|PR[0-9]|S[01]|ACH-?[0-9]{2})\b|\b[Oo]ndas? [0-9]"
)


def _arquivos():
    for pasta in PASTAS:
        if not (RAIZ / pasta).is_dir():
            continue
        for caminho in (RAIZ / pasta).rglob("*"):
            if "__pycache__" in caminho.parts or not caminho.is_file():
                continue
            yield caminho


def _nome_tem_codigo(nome: str) -> bool:
    return bool(CODIGO_EM_NOME_SNAKE.search(nome) or CODIGO_EM_NOME_CAMEL.search(nome))


def _nomes_definidos(arvore):
    for no in ast.walk(arvore):
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            yield no.lineno, no.name
        elif isinstance(no, ast.arg):
            yield no.lineno, no.arg
        elif isinstance(no, ast.Name) and isinstance(no.ctx, ast.Store):
            yield no.lineno, no.id
        elif isinstance(no, ast.Attribute) and isinstance(no.ctx, ast.Store):
            yield no.lineno, no.attr
        elif isinstance(no, (ast.Import, ast.ImportFrom)):
            modulo = getattr(no, "module", None) or ""
            for parte in modulo.split("."):
                yield no.lineno, parte
            for apelido in no.names:
                for parte in apelido.name.split("."):
                    yield no.lineno, parte
                if apelido.asname:
                    yield no.lineno, apelido.asname


def _docstrings(arvore):
    for no in ast.walk(arvore):
        if isinstance(
            no, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
        ):
            documento = ast.get_docstring(no, clean=False)
            if documento:
                yield no.body[0].lineno, documento


def test_nenhum_codigo_de_planejamento_em_nomes_valores_ou_textos() -> None:
    violacoes = []
    for caminho in _arquivos():
        relativo = caminho.relative_to(RAIZ).as_posix()
        if any(
            _nome_tem_codigo(parte.split(".")[0])
            for parte in caminho.relative_to(RAIZ).parts
        ):
            violacoes.append(f"{relativo}: nome de arquivo ou pasta")
        if caminho.suffix in EXTENSOES_TEXTO:
            for numero, linha in enumerate(
                caminho.read_text(encoding="utf-8").splitlines(), 1
            ):
                if CODIGO_EM_TEXTO.search(linha):
                    violacoes.append(f"{relativo}:{numero}: texto")
            continue
        if caminho.suffix != ".py":
            continue
        fonte = caminho.read_bytes()
        arvore = ast.parse(fonte, filename=relativo)
        violacoes += [
            f"{relativo}:{linha}: nome {nome}"
            for linha, nome in _nomes_definidos(arvore)
            if _nome_tem_codigo(nome)
        ]
        docstrings = {
            id(no.body[0].value)
            for no in ast.walk(arvore)
            if isinstance(
                no, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
            )
            and ast.get_docstring(no) is not None
        }
        for no in ast.walk(arvore):
            if (
                isinstance(no, ast.Constant)
                and isinstance(no.value, str)
                and id(no) not in docstrings
                and CODIGO_EM_VALOR.search(no.value)
            ):
                violacoes.append(f"{relativo}:{no.lineno}: valor {no.value[:40]!r}")
        violacoes += [
            f"{relativo}:{linha}: docstring"
            for linha, documento in _docstrings(arvore)
            if CODIGO_EM_TEXTO.search(documento)
        ]
        for peca in tokenize.tokenize(io.BytesIO(fonte).readline):
            if peca.type == tokenize.COMMENT and CODIGO_EM_TEXTO.search(peca.string):
                violacoes.append(f"{relativo}:{peca.start[0]}: comentário")
    assert violacoes == [], "\n".join(violacoes)


def test_revisoes_do_alembic_tem_nome_descritivo() -> None:
    pasta_migrations = RAIZ / "migrations"
    if not pasta_migrations.is_dir():
        pytest.skip("Projeto sem pasta migrations/")
    revisoes = []
    for arquivo in pasta_migrations.rglob("*.py"):
        arvore = ast.parse(arquivo.read_bytes(), filename=str(arquivo))
        for no in arvore.body:
            alvos = (
                no.targets
                if isinstance(no, ast.Assign)
                else [getattr(no, "target", None)]
            )
            valor = getattr(no, "value", None)
            if (
                isinstance(valor, ast.Constant)
                and isinstance(valor.value, str)
                and any(
                    isinstance(alvo, ast.Name)
                    and alvo.id in {"revision", "down_revision"}
                    for alvo in alvos
                )
            ):
                revisoes.append((arquivo.name, valor.value))
    if not revisoes:
        pytest.skip("Nenhuma revisão do Alembic encontrada em migrations/")
    assert [
        nome for nome, revisao in revisoes if REVISAO_HEXADECIMAL.match(revisao)
    ] == []
    assert [nome for nome, revisao in revisoes if len(revisao) > 32] == []
