"""Numeração e verificação dos planos de implementação (prefixo ``IP-NNNN_``).

Requer Python 3.10 ou superior e Git; usa apenas a biblioteca padrão.

Uso::

    python .agents/skills/organize-plans/scripts/planos.py inventario
    python .agents/skills/organize-plans/scripts/planos.py proximo
    python .agents/skills/organize-plans/scripts/planos.py verificar
    python .agents/skills/organize-plans/scripts/planos.py onde-paramos --diario "..." --proximo-passo "..." [--situacao "..."] [--simular]

``onde-paramos`` atualiza o "Onde paramos" e o Diário do plano com etapas de uma vez
(``onde_paramos.py``): o agente não edita essas linhas à mão.

``verificar`` é o mesmo conjunto de regras que ``.agents/skills/organize-plans/tests/test_planos_numerados.py``
impõe; sai com código 1 e lista os problemas quando alguma regra é quebrada. Inclui
o nível de dificuldade: obrigatório em todo plano da fila e igual na coluna da fila;
e, no plano com etapas, o painel da seção ``## Progresso`` (skill organize-plans,
regra 7).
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
MAXIMO_PALAVRAS = 7

STATUS_VALIDOS = {
    "proposto",
    "aprovado",
    "em_execucao",
    "implementado",
    "homologado",
    "descontinuado",
}
STATUS_NA_FILA = {"proposto", "aprovado", "em_execucao"}
STATUS_PROIBIDOS_EM_IMPLEMENTADOS = STATUS_NA_FILA
DESCARTADO_NO_README = re.compile(r"^- IP-(\d{4})\b", re.M)

NIVEIS_DE_DIFICULDADE = {
    "facil": "Fácil",
    "medio": "Médio",
    "dificil": "Difícil",
    "extremo": "Extremo",
}

LINK_PARA_PLANO = re.compile(
    r"(implementation_plan|implemented)/([A-Za-z0-9_.\-]+\.md)"
)

SECAO_PROGRESSO = re.compile(r"^## (?:\d+\.\s*)?Progresso\s*$", re.M)
SECAO_DIARIO = re.compile(r"^## (?:\d+\.\s*)?Diário de execução\s*$", re.M)
ATUALIZADO_EM = re.compile(r"Atualizado em (\d{4}-\d{2}-\d{2})")
ENTRADA_DO_DIARIO = re.compile(r"^- \*\*(\d{4}-\d{2}-\d{2})\*\*", re.M)
DATA = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
LINK_MARKDOWN = re.compile(r"\]\(([^)#\s]+\.md)(?:#[^)]*)?\)")
SITUACOES_DA_ETAPA = (
    "não iniciada",
    "em execução",
    "pausada",
    "bloqueada",
    "concluída",
)
COLUNAS_DO_PROGRESSO = (
    "Ordem",
    "Etapa",
    "Nome",
    "Situação",
    "Plano da etapa",
    "Começou",
    "Terminou",
    "Prova",
)
STATUS_DO_PLANO_DA_ETAPA = {
    "não iniciada": {"proposto", "aprovado"},
    "concluída": {"implementado", "homologado"},
}
CELULA_VAZIA = {"", "-"}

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
        if pasta.exists()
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


def numeros_descartados() -> list[int]:
    """Números dos planos descartados e removidos, lidos da seção "Descartados" da fila."""
    if not FILA.exists():
        return []
    texto = FILA.read_text(encoding="utf-8")
    if "## Descartados" not in texto:
        return []
    secao = texto.split("## Descartados", 1)[1].split("\n## ", 1)[0]
    return [int(n) for n in DESCARTADO_NO_README.findall(secao)]


def proximo_numero() -> int:
    """Maior número já usado nas duas pastas ou descartado, mais um. Nunca reutiliza."""
    usados = [n for n in (numero(arquivo) for arquivo in planos()) if n is not None]
    return max([*usados, *numeros_descartados()], default=0) + 1


def plano_com_progresso_padrao() -> Path:
    """Encontra o único plano pendente que possui painel ``## Progresso``."""
    from onde_paramos import PedidoRecusadoError

    candidatos = [
        arquivo
        for arquivo in sorted(PASTA_PENDENTES.glob("IP-*.md"))
        if SECAO_PROGRESSO.search(arquivo.read_text(encoding="utf-8"))
    ]
    if not candidatos:
        raise PedidoRecusadoError(
            "Nenhum plano pendente com seção '## Progresso' encontrado; passe --arquivo."
        )
    if len(candidatos) > 1:
        nomes = ", ".join(c.name for c in candidatos)
        raise PedidoRecusadoError(
            f"Há mais de um plano com '## Progresso' ({nomes}); passe --arquivo."
        )
    return candidatos[0]


def _arquivos_de_texto() -> list[Path]:
    """Arquivos versionados ou novos ainda não ignorados."""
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


def _e_decisao(arquivo: Path) -> bool:
    """O arquivo de uma decisão, a que vale ou a encerrada (``DEC-NNNN_assunto.md``)."""
    partes = arquivo.relative_to(RAIZ).parts
    return partes[:2] == (".metadocs", "decisoes") and arquivo.name.startswith("DEC-")


def _relativo(arquivo: Path) -> str:
    """Caminho a partir da raiz do repositório; só o nome para arquivo fora dele."""
    try:
        return arquivo.resolve().relative_to(RAIZ).as_posix()
    except ValueError:
        return arquivo.name


def _secao(texto: str, inicio: re.Match) -> str:
    """Texto do cabeçalho ``## `` encontrado até o próximo ``## `` (ou o fim)."""
    resto = texto[inicio.end() :]
    proximo = re.search(r"^## ", resto, re.M)
    return resto[: proximo.start()] if proximo else resto


def _conferir_a_ordem(relativo: str, ordens: list[str]) -> list[str]:
    """A Ordem de execução é 1, 2, 3... na sequência das linhas, sem buraco."""
    esperado = [str(item) for item in range(1, len(ordens) + 1)]
    if ordens == esperado:
        return []
    return [
        f"{relativo}: a coluna Ordem do Progresso deve ser 1 a {len(ordens)}, na"
        f" sequência das linhas; está {', '.join(ordens)}"
    ]


def _tabelas(texto: str) -> list[tuple[list[str], list[list[str]]]]:
    """Tabelas Markdown do texto: (cabeçalho, linhas), cada célula já sem espaços."""
    tabelas = []
    bloco: list[str] = []
    for linha in [*texto.splitlines(), ""]:
        if linha.lstrip().startswith("|"):
            bloco.append(linha.strip())
            continue
        if len(bloco) >= 2:
            celulas = [
                [celula.strip() for celula in linha_da_tabela.strip("|").split("|")]
                for linha_da_tabela in bloco
            ]
            tabelas.append((celulas[0], celulas[2:]))
        bloco = []
    return tabelas


def _situacao(celula: str) -> str | None:
    """A situação da etapa sem o emoji do começo, ou ``None`` se estiver fora da lista."""
    texto = re.sub(r"^\W+", "", celula).strip().lower()
    return texto if texto in SITUACOES_DA_ETAPA else None


def problemas_do_progresso(arquivo: Path) -> list[str]:
    """Regras do painel ``## Progresso`` do plano com etapas; vazia se não houver painel."""
    texto = arquivo.read_text(encoding="utf-8")
    inicio = SECAO_PROGRESSO.search(texto)
    if inicio is None:
        return []
    relativo = _relativo(arquivo)
    progresso = _secao(texto, inicio)
    tabela = next(
        (t for t in _tabelas(progresso) if {"Etapa", "Situação"} <= set(t[0])), None
    )
    if tabela is None:
        return [f"{relativo}: seção Progresso sem a tabela das etapas"]
    colunas, linhas = tabela
    faltando = [nome for nome in COLUNAS_DO_PROGRESSO if nome not in colunas]
    if faltando:
        return [
            f"{relativo}: tabela do Progresso sem as colunas " + ", ".join(faltando)
        ]
    indice = {nome: colunas.index(nome) for nome in COLUNAS_DO_PROGRESSO}
    encontrados = []
    nomes_no_progresso: dict[str, str] = {}
    ordem_no_progresso: dict[str, str] = {}
    datas_da_tabela: list[str] = []
    situacoes: list[str | None] = []
    for linha in linhas:
        celula = {
            nome: linha[posicao] if posicao < len(linha) else ""
            for nome, posicao in indice.items()
        }
        etapa = celula["Etapa"]
        if etapa in nomes_no_progresso:
            encontrados.append(f"{relativo}: etapa {etapa} repetida no Progresso")
        nomes_no_progresso[etapa] = celula["Nome"]
        ordem_no_progresso[etapa] = celula["Ordem"]
        situacao = _situacao(celula["Situação"])
        situacoes.append(situacao)
        if situacao is None:
            encontrados.append(
                f"{relativo}: etapa {etapa} com situação fora da lista "
                f"({celula['Situação']!r}); use " + ", ".join(SITUACOES_DA_ETAPA)
            )
            continue
        comecou = DATA.findall(celula["Começou"])
        terminou = DATA.findall(celula["Terminou"])
        datas_da_tabela += comecou + terminou
        if situacao == "não iniciada" and comecou:
            encontrados.append(
                f"{relativo}: etapa {etapa} não iniciada com data em Começou"
            )
        if situacao != "não iniciada" and not comecou:
            encontrados.append(
                f"{relativo}: etapa {etapa} {situacao} sem a data em Começou"
            )
        if situacao == "concluída":
            if not terminou:
                encontrados.append(
                    f"{relativo}: etapa {etapa} concluída sem a data em Terminou"
                )
            if celula["Prova"] in CELULA_VAZIA:
                encontrados.append(
                    f"{relativo}: etapa {etapa} concluída sem a prova (commits, log da suíte)"
                )
        elif terminou:
            encontrados.append(
                f"{relativo}: etapa {etapa} com data em Terminou sem estar concluída"
            )
        for alvo in LINK_MARKDOWN.findall(celula["Plano da etapa"]):
            plano_da_etapa = (arquivo.parent / alvo).resolve()
            if not plano_da_etapa.exists():
                encontrados.append(
                    f"{relativo}: etapa {etapa} aponta para um plano que não existe ({alvo})"
                )
                continue
            status = cabecalho(plano_da_etapa).get("status")
            permitidos = STATUS_DO_PLANO_DA_ETAPA.get(situacao)
            if permitidos and status not in permitidos:
                encontrados.append(
                    f"{relativo}: etapa {etapa} está {situacao}, mas "
                    f"{plano_da_etapa.name} está {status!r}"
                )
    restante = texto[: inicio.start()] + texto[inicio.end() + len(progresso) :]
    desenho = next(
        (t for t in _tabelas(restante) if {"Etapa", "Depende de"} <= set(t[0])), None
    )
    if desenho is not None:
        posicao_etapa = desenho[0].index("Etapa")
        posicao_nome = desenho[0].index("Nome") if "Nome" in desenho[0] else None
        nomes_no_desenho = {
            linha[posicao_etapa]: (
                linha[posicao_nome] if posicao_nome is not None else ""
            )
            for linha in desenho[1]
            if len(linha) == len(desenho[0])
        }
        for etapa in sorted(set(nomes_no_desenho) - set(nomes_no_progresso)):
            encontrados.append(
                f"{relativo}: etapa {etapa} do desenho falta no Progresso"
            )
        for etapa in sorted(set(nomes_no_progresso) - set(nomes_no_desenho)):
            encontrados.append(
                f"{relativo}: etapa {etapa} do Progresso falta no desenho"
            )
        for etapa in sorted(set(nomes_no_progresso) & set(nomes_no_desenho)):
            if (
                posicao_nome is not None
                and nomes_no_progresso[etapa] != nomes_no_desenho[etapa]
            ):
                encontrados.append(
                    f"{relativo}: etapa {etapa} com nome diferente no Progresso e no desenho"
                )
        if "Ordem" in desenho[0]:
            posicao_ordem = desenho[0].index("Ordem")
            for linha in desenho[1]:
                etapa = linha[posicao_etapa]
                if (
                    etapa in ordem_no_progresso
                    and linha[posicao_ordem] != ordem_no_progresso[etapa]
                ):
                    encontrados.append(
                        f"{relativo}: etapa {etapa} com Ordem diferente no Progresso"
                        " e no desenho"
                    )
    encontrados += _conferir_a_ordem(relativo, list(ordem_no_progresso.values()))
    atualizado = ATUALIZADO_EM.search(progresso)
    if atualizado is None:
        encontrados.append(
            f"{relativo}: Progresso sem 'Atualizado em AAAA-MM-DD' em Onde paramos"
        )
    else:
        data = atualizado.group(1)
        if datas_da_tabela and max(datas_da_tabela) > data:
            encontrados.append(
                f"{relativo}: Onde paramos ({data}) é mais antigo que a tabela "
                f"({max(datas_da_tabela)})"
            )
        diario = SECAO_DIARIO.search(texto)
        entradas = ENTRADA_DO_DIARIO.findall(_secao(texto, diario)) if diario else []
        if not entradas:
            encontrados.append(
                f"{relativo}: plano com Progresso sem entrada no Diário de execução"
            )
        elif max(entradas) != data:
            encontrados.append(
                f"{relativo}: Onde paramos ({data}) e a entrada mais nova do Diário "
                f"({max(entradas)}) devem ter a mesma data"
            )
    if cabecalho(arquivo).get("status") in {"implementado", "homologado"} and any(
        situacao != "concluída" for situacao in situacoes
    ):
        encontrados.append(
            f"{relativo}: plano implementado com etapa ainda não concluída no Progresso"
        )
    return encontrados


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
        if status == "descartado":
            encontrados.append(
                f"{relativo}: plano descartado sai com git rm, com o motivo no commit "
                "e o número na seção Descartados do README da fila"
            )
        elif status not in STATUS_VALIDOS:
            encontrados.append(f"{relativo}: status ausente ou inválido ({status!r})")
        elif (
            arquivo.parent == PASTA_IMPLEMENTADOS
            and status in STATUS_PROIBIDOS_EM_IMPLEMENTADOS
        ):
            encontrados.append(
                f"{relativo}: status {status!r} não pode ficar em implemented/"
            )
        nivel = campos.get("nivel_de_dificuldade")
        if nivel is not None and nivel not in NIVEIS_DE_DIFICULDADE:
            encontrados.append(
                f"{relativo}: nivel_de_dificuldade inválido ({nivel!r}); use "
                + ", ".join(NIVEIS_DE_DIFICULDADE)
            )
        encontrados.extend(problemas_do_progresso(arquivo))
        if arquivo.parent == PASTA_PENDENTES and status in STATUS_NA_FILA:
            if nivel is None:
                encontrados.append(
                    f"{relativo}: plano na fila sem nivel_de_dificuldade no cabeçalho"
                )
            pendentes.append((arquivo.name, NIVEIS_DE_DIFICULDADE.get(nivel or "")))
    if not FILA.exists():
        encontrados.append(
            f"{FILA.relative_to(RAIZ).as_posix()}: fila de implementação ausente"
        )
    else:
        linhas_da_fila = FILA.read_text(encoding="utf-8").splitlines()
        for nome, rotulo in pendentes:
            linhas = [linha for linha in linhas_da_fila if nome in linha]
            if len(linhas) != 1:
                encontrados.append(
                    f"{nome}: deve aparecer em exatamente uma linha da fila (README.md)"
                )
            elif rotulo and f"| {rotulo} |" not in linhas[0]:
                encontrados.append(
                    f"{nome}: a coluna Dificuldade da fila deve mostrar {rotulo!r}, como o cabeçalho"
                )
    descartados = numeros_descartados()
    for n in sorted({n for n in descartados if descartados.count(n) > 1}):
        encontrados.append(f"IP-{n:04d}: aparece mais de uma vez em Descartados")
    for n in sorted(set(descartados) & set(vistos)):
        encontrados.append(
            f"IP-{n:04d}: está em Descartados e ainda existe como arquivo"
        )
    existentes = {
        "implementation_plan": {
            a.name for a in PASTA_PENDENTES.glob("*.md")
        }
        if PASTA_PENDENTES.exists()
        else set(),
        "implemented": {
            a.name for a in PASTA_IMPLEMENTADOS.glob("*.md")
        }
        if PASTA_IMPLEMENTADOS.exists()
        else set(),
    }
    for arquivo in _arquivos_de_texto():
        if _e_decisao(arquivo):
            continue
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
    if comando == "onde-paramos":
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from onde_paramos import executar

        return executar(
            sys.argv[2:],
            plano_com_progresso_padrao,
            problemas_do_progresso,
        )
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
