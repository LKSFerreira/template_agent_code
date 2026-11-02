"""Numeração e verificação dos planos de implementação (prefixo ``IP-NNNN_``).

Requer Python 3.10 ou superior e Git; usa apenas a biblioteca padrão.

Uso::

    python .agents/skills/organize-plans/scripts/planos.py inventario
    python .agents/skills/organize-plans/scripts/planos.py proximo
    python .agents/skills/organize-plans/scripts/planos.py verificar

``verificar`` confere todas as regras da skill ``organize-plans``; sai com código 1 e
lista os problemas quando alguma regra é quebrada. Projetos podem chamá-lo na suíte de
testes ou no CI.
"""

import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[4]
PASTA_PENDENTES = RAIZ / ".metadocs" / "implementation_plan"
PASTA_IMPLEMENTADOS = RAIZ / ".metadocs" / "implemented"
FILA = PASTA_PENDENTES / "README.md"

NOME_VALIDO = re.compile(r"^IP-(\d{4})_([a-z0-9]+(?:_[a-z0-9]+)*)\.md$")
# Códigos de planejamento proibidos em nomes (mesma família de test_nomes_sem_codigos.py).
CODIGO_NO_NOME = re.compile(
    r"(?:^|_)(?:h[0-9]|pr[0-9]|s[0-9]|e[0-9]|pn[0-9]|onda[0-9]*|ach[0-9]+|[a-z]{1,2}[0-9]+[a-z]*)(?:_|$)"
)
CONECTIVOS = {
    "a",
    "o",
    "as",
    "os",
    "ao",
    "aos",
    "de",
    "do",
    "da",
    "dos",
    "das",
    "e",
    "em",
    "no",
    "na",
    "nos",
    "nas",
    "por",
    "pelo",
    "pela",
    "para",
    "com",
    "sem",
}
MAXIMO_PALAVRAS = 3

STATUS_VALIDOS = {
    "proposto",
    "aprovado",
    "em_execucao",
    "implementado",
    "homologado",
    "descontinuado",
    "descartado",
}
STATUS_NA_FILA = {"proposto", "aprovado", "em_execucao"}
STATUS_PROIBIDOS_EM_IMPLEMENTADOS = STATUS_NA_FILA | {"descartado"}

LINK_PARA_PLANO = re.compile(
    r"(implementation_plan|implemented)/([A-Za-z0-9_.\-]+\.md)"
)
PASTAS_IGNORADAS = {
    ".git",
    ".venv",
    "node_modules",
    ".tmp",
    "__pycache__",
    ".pytest_cache",
}


def planos() -> list[Path]:
    """Todos os planos das duas pastas, sem o arquivo da fila."""
    return sorted(
        arquivo
        for pasta in (PASTA_PENDENTES, PASTA_IMPLEMENTADOS)
        for arquivo in pasta.glob("*.md")
        if arquivo.name != FILA.name
    )


def cabecalho(arquivo: Path) -> dict[str, str]:
    """Campos simples (``chave: valor``) do bloco YAML do início do arquivo."""
    texto = arquivo.read_text(encoding="utf-8")
    if not texto.startswith("---"):
        return {}
    bloco = texto.split("---", 2)[1]
    campos = {}
    for linha in bloco.splitlines():
        if ":" in linha and not linha.startswith((" ", "-")):
            chave, valor = linha.split(":", 1)
            campos[chave.strip()] = valor.strip()
    return campos


def data_de_criacao_no_git(arquivo: Path) -> str:
    """Instante do commit em que o arquivo nasceu, seguindo renomeações."""
    resultado = subprocess.run(
        [
            "git",
            "log",
            "--diff-filter=A",
            "--follow",
            "--format=%aI",
            "--",
            str(arquivo),
        ],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        check=False,
    )
    linhas = resultado.stdout.split()
    return linhas[-1] if linhas else ""


def numero(arquivo: Path) -> int | None:
    correspondencia = NOME_VALIDO.match(arquivo.name)
    return int(correspondencia.group(1)) if correspondencia else None


def proximo_numero() -> int:
    """Maior número já usado nas duas pastas, mais um. Números nunca são reutilizados."""
    usados = [n for n in (numero(arquivo) for arquivo in planos()) if n is not None]
    return max(usados, default=0) + 1


def _arquivos_de_texto() -> list[Path]:
    """Arquivos versionados ou novos ainda não ignorados; arquivos pessoais ignorados ficam de fora."""
    resultado = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    arquivos = []
    for nome in resultado.stdout.splitlines():
        arquivo = RAIZ / nome
        if set(Path(nome).parts) & PASTAS_IGNORADAS or not arquivo.is_file():
            continue
        if arquivo.suffix in {".md", ".py", ".sh", ".yaml", ".yml", ".toml", ".json"}:
            arquivos.append(arquivo)
    return arquivos


def problemas() -> list[str]:
    """Lista cada regra quebrada; vazia quando tudo está certo."""
    encontrados = []
    vistos: dict[int, Path] = {}
    pendentes = []
    for arquivo in planos():
        relativo = arquivo.relative_to(RAIZ).as_posix()
        correspondencia = NOME_VALIDO.match(arquivo.name)
        if not correspondencia:
            encontrados.append(f"{relativo}: nome fora do padrão IP-NNNN_assunto.md")
            continue
        n, assunto = int(correspondencia.group(1)), correspondencia.group(2)
        if n in vistos:
            encontrados.append(
                f"{relativo}: número IP-{n:04d} repetido em {vistos[n].relative_to(RAIZ).as_posix()}"
            )
        vistos[n] = arquivo
        if CODIGO_NO_NOME.search(assunto):
            encontrados.append(f"{relativo}: código de letra e número no nome")
        palavras = [p for p in assunto.split("_") if p not in CONECTIVOS]
        if len(palavras) > MAXIMO_PALAVRAS:
            encontrados.append(
                f"{relativo}: {len(palavras)} palavras no assunto (máximo {MAXIMO_PALAVRAS}, sem contar conectivos)"
            )
        campos = cabecalho(arquivo)
        status = campos.get("status")
        if status not in STATUS_VALIDOS:
            encontrados.append(f"{relativo}: status ausente ou inválido ({status!r})")
        elif (
            arquivo.parent == PASTA_IMPLEMENTADOS
            and status in STATUS_PROIBIDOS_EM_IMPLEMENTADOS
        ):
            encontrados.append(
                f"{relativo}: status {status!r} não pode ficar em implemented/"
            )
        if arquivo.parent == PASTA_PENDENTES and status in STATUS_NA_FILA:
            pendentes.append(arquivo.name)
    if not FILA.exists():
        encontrados.append(
            f"{FILA.relative_to(RAIZ).as_posix()}: fila de implementação ausente"
        )
    else:
        linhas_da_fila = FILA.read_text(encoding="utf-8").splitlines()
        for nome in pendentes:
            if sum(nome in linha for linha in linhas_da_fila) != 1:
                encontrados.append(
                    f"{nome}: deve aparecer em exatamente uma linha da fila (README.md)"
                )
    existentes = {
        "implementation_plan": {a.name for a in PASTA_PENDENTES.glob("*.md")},
        "implemented": {a.name for a in PASTA_IMPLEMENTADOS.glob("*.md")},
    }
    for arquivo in _arquivos_de_texto():
        try:
            texto = arquivo.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pasta, nome in LINK_PARA_PLANO.findall(texto):
            if nome not in existentes[pasta]:
                encontrados.append(
                    f"{arquivo.relative_to(RAIZ).as_posix()}: link quebrado para {pasta}/{nome}"
                )
    return sorted(set(encontrados))


def inventario() -> None:
    """Tabela para decidir a numeração: arquivo, pasta, status e data de nascimento no Git."""
    linhas = []
    for arquivo in planos():
        campos = cabecalho(arquivo)
        linhas.append(
            (
                data_de_criacao_no_git(arquivo),
                arquivo.parent.name,
                arquivo.name,
                campos.get("status", "(sem cabeçalho)"),
                campos.get("implementado_em", ""),
            )
        )
    print("| Nascimento no Git | Pasta | Arquivo | Status | Implementado em |")
    print("|---|---|---|---|---|")
    for linha in sorted(linhas):
        print("| " + " | ".join(linha) + " |")


def main() -> int:
    comando = sys.argv[1] if len(sys.argv) > 1 else ""
    if comando == "inventario":
        inventario()
        return 0
    if comando == "proximo":
        print(f"IP-{proximo_numero():04d}")
        return 0
    if comando == "verificar":
        lista = problemas()
        for problema in lista:
            print(problema)
        print("ok" if not lista else f"{len(lista)} problema(s)")
        return 1 if lista else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
