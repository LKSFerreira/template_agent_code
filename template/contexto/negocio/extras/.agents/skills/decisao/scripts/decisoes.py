"""Decisões do projeto (prefixo ``DEC-NNNN_``): índice, páginas por assunto, número e verificação.

Requer Python 3.10 ou superior e Git; usa apenas a biblioteca padrão.

Uma decisão por arquivo. As que valem ficam em ``.metadocs/decisoes/``; as que não
valem mais (substituídas ou descartadas) ficam em ``.metadocs/decisoes/encerradas/``.
Decisão aceita não se edita: se mudar, nasce outra que a substitui; se cair, o status
passa a ``descartada``, com o motivo numa seção ``## Descarte`` no fim. Cada decisão
que vale diz os seus assuntos, de uma lista fechada (``ASSUNTOS``), e este script gera
o índice ``README.md`` e uma página por assunto em ``assuntos/``, com o texto de cada
decisão que vale naquele assunto.

Uso::

    python .agents/skills/decisao/scripts/decisoes.py proximo
    python .agents/skills/decisao/scripts/decisoes.py indice
    python .agents/skills/decisao/scripts/decisoes.py verificar
    python .agents/skills/decisao/scripts/decisoes.py citacoes
    python .agents/skills/decisao/scripts/decisoes.py citacoes trocar

``citacoes`` lista cada citação de decisão encerrada em documento vivo e em código, com
a decisão que vale hoje; ``citacoes trocar`` grava a troca.

``verificar`` é o mesmo conjunto de regras que ``.agents/skills/decisao/tests/test_decisoes.py``
impõe; sai com código 1 e lista os problemas quando alguma regra é quebrada.
"""

import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[4]
PASTA = RAIZ / ".metadocs" / "decisoes"
INDICE = "README.md"
ENCERRADAS = "encerradas"
PAGINAS_DE_ASSUNTO = "assuntos"
PASTAS_DO_PLANO_COM_ETAPAS = (
    RAIZ / ".metadocs" / "implementation_plan",
    RAIZ / ".metadocs" / "implemented",
)

NOME_VALIDO = re.compile(r"^DEC-(\d{4})_([a-z0-9]+(?:_[a-z0-9]+)*)\.md$")
TIPOS = {"negocio": "Negócio", "arquitetura": "Arquitetura", "operacao": "Operação"}
STATUS = {"valendo", "substituida", "descartada"}
# Lista fechada: assunto novo do projeto entra aqui de propósito, junto com a primeira
# decisão dele. Texto livre partiria o mesmo assunto em nomes parecidos.
ASSUNTOS = {
    "arquitetura": "Arquitetura",
    "infraestrutura": "Infraestrutura",
    "banco": "Banco de dados",
    "api": "API",
    "seguranca": "Segurança",
    "configuracao": "Configuração",
    "interface": "Interface e usabilidade",
    "testes": "Testes e qualidade",
    "forma_de_trabalho": "Forma de trabalho",
}
CAMPOS_OBRIGATORIOS = (
    "titulo",
    "tipo",
    "status",
    "decidido_em",
    "decidido_por",
    "substitui",
    "substituido_por",
)
# O que pode mudar depois de decidida: o status, a ligação com a substituta, os
# assuntos (a classificação para a busca, não a decisão) e o motivo do descarte,
# acrescentado no fim. O resto é a decisão e não se edita.
CAMPOS_QUE_MUDAM = ("status:", "substituido_por:", "assuntos:")
INICIO_DO_DESCARTE = "\n## Descarte"
INICIO_DA_DECISAO = "**Decisão:**"
FIM_DA_DECISAO = "**Alternativas:**"
AVISO_DE_GERADO = (
    "> Gerado por `python .agents/skills/decisao/scripts/decisoes.py indice`. "
    "Não edite à mão."
)


@dataclass(frozen=True)
class Decisao:
    """Uma decisão lida do arquivo."""

    arquivo: Path
    numero: int
    titulo: str
    tipos: tuple[str, ...]
    assuntos: tuple[str, ...]
    status: str
    substitui: tuple[int, ...]
    substituido_por: int | None
    decidido_em: str
    campos: dict[str, str]

    @property
    def codigo(self) -> str:
        return f"DEC-{self.numero:04d}"

    @property
    def encerrada(self) -> bool:
        return self.arquivo.parent.name == ENCERRADAS


@dataclass(frozen=True)
class Etapa:
    """Uma etapa do plano com etapas: o número, o nome, os assuntos e onde ela está."""

    ordem: int
    numero: str
    nome: str
    assuntos: tuple[str, ...]
    situacao: str
    plano: str | None


def _tabelas_markdown(texto: str) -> list[tuple[list[str], list[list[str]]]]:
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


def plano_com_etapas() -> Path | None:
    """O plano que possui mapa de etapas com a coluna ``Assuntos``, se existir."""
    for pasta in PASTAS_DO_PLANO_COM_ETAPAS:
        if not pasta.exists():
            continue
        for arquivo in sorted(pasta.glob("IP-*.md")):
            tabelas = _tabelas_markdown(arquivo.read_text(encoding="utf-8"))
            if any({"Etapa", "Assuntos"} <= set(tabela[0]) for tabela in tabelas):
                return arquivo
    return None


def etapas_do_plano_principal(arquivo: Path | None = None) -> list[Etapa]:
    """As etapas da tabela do mapa (com a coluna Assuntos), com a situação do Progresso.

    O link do plano de cada etapa vem do Progresso, relativo à raiz do projeto.

    Exemplo de uso::

        etapas = etapas_do_plano_principal()
    """
    arquivo = arquivo or plano_com_etapas()
    if arquivo is None:
        return []
    tabelas = _tabelas_markdown(arquivo.read_text(encoding="utf-8"))
    mapa = next((t for t in tabelas if {"Etapa", "Assuntos"} <= set(t[0])), None)
    progresso = next((t for t in tabelas if {"Etapa", "Situação"} <= set(t[0])), None)
    if mapa is None:
        return []
    situacao_e_plano: dict[str, tuple[str, str | None]] = {}
    if progresso is not None:
        cabecalho_progresso = progresso[0]
        for linha in progresso[1]:
            if len(linha) != len(cabecalho_progresso):
                continue
            celula = dict(zip(cabecalho_progresso, linha, strict=True))
            link = re.search(r"\]\(([^)]+\.md)\)", celula.get("Plano da etapa", ""))
            plano = (
                Path(os.path.normpath(arquivo.parent / link.group(1)))
                .relative_to(RAIZ)
                .as_posix()
                if link
                else None
            )
            situacao_e_plano[celula["Etapa"]] = (celula["Situação"], plano)
    etapas = []
    for linha in mapa[1]:
        if len(linha) != len(mapa[0]):
            continue
        celula = dict(zip(mapa[0], linha, strict=True))
        situacao, plano = situacao_e_plano.get(celula["Etapa"], ("", None))
        etapas.append(
            Etapa(
                ordem=int(celula["Ordem"]) if celula.get("Ordem", "").isdigit() else 0,
                numero=celula["Etapa"],
                nome=celula.get("Nome", ""),
                assuntos=_lista(celula["Assuntos"]),
                situacao=situacao,
                plano=plano,
            )
        )
    return etapas


def problemas_das_etapas(etapas: list[Etapa]) -> list[str]:
    """Toda etapa tem de um a três assuntos, da mesma lista fechada das decisões."""
    encontrados = []
    for etapa in etapas:
        rotulo = f"plano com etapas, etapa {etapa.numero}"
        if not 1 <= len(etapa.assuntos) <= 3:
            encontrados.append(
                f"{rotulo}: a coluna Assuntos precisa de um a três assuntos da lista ASSUNTOS"
            )
        desconhecidos = set(etapa.assuntos) - set(ASSUNTOS)
        if desconhecidos:
            encontrados.append(
                f"{rotulo}: assunto fora da lista: {', '.join(sorted(desconhecidos))}"
            )
    return encontrados


def _lista(valor: str) -> tuple[str, ...]:
    valor = valor.strip()
    if valor in {"", "[]", "null"}:
        return ()
    return tuple(
        parte.strip() for parte in valor.strip("[]").split(",") if parte.strip()
    )


def _numero_de(codigo: str) -> int | None:
    correspondencia = re.fullmatch(r"DEC-(\d{4})", codigo.strip())
    return int(correspondencia.group(1)) if correspondencia else None


def cabecalho(texto: str) -> dict[str, str]:
    """Campos simples (``chave: valor``) do bloco YAML do início do arquivo."""
    if not texto.startswith("---"):
        return {}
    campos = {}
    for linha in texto.split("---", 2)[1].splitlines():
        if ":" in linha and not linha.startswith((" ", "-")):
            chave, valor = linha.split(":", 1)
            campos[chave.strip()] = valor.strip()
    return campos


def arquivos(pasta: Path = PASTA) -> list[Path]:
    """Arquivos de decisão das duas pastas (as que valem e as encerradas)."""
    if not pasta.exists():
        return []
    return sorted(
        (
            *(a for a in pasta.glob("*.md") if a.name != INDICE),
            *(pasta / ENCERRADAS).glob("*.md"),
        ),
        key=lambda arquivo: arquivo.name,
    )


def ler(arquivo: Path) -> Decisao | None:
    """A decisão do arquivo, ou ``None`` se o nome estiver fora do padrão."""
    correspondencia = NOME_VALIDO.match(arquivo.name)
    if not correspondencia:
        return None
    campos = cabecalho(arquivo.read_text(encoding="utf-8"))
    return Decisao(
        arquivo=arquivo,
        numero=int(correspondencia.group(1)),
        titulo=campos.get("titulo", ""),
        tipos=_lista(campos.get("tipo", "")),
        assuntos=_lista(campos.get("assuntos", "")),
        status=campos.get("status", ""),
        substitui=tuple(
            n for n in (_numero_de(c) for c in _lista(campos.get("substitui", ""))) if n
        ),
        substituido_por=_numero_de(campos.get("substituido_por", "") or ""),
        decidido_em=campos.get("decidido_em", ""),
        campos=campos,
    )


def proximo_numero(pasta: Path = PASTA) -> int:
    """Maior número já usado nas duas pastas, mais um. Números nunca são reutilizados."""
    usados = [d.numero for d in (ler(a) for a in arquivos(pasta)) if d]
    return max(usados, default=0) + 1


def texto_da_decisao(arquivo: Path) -> str:
    """O trecho entre ``**Decisão:**`` e ``**Alternativas:**``, para a página do assunto."""
    texto = arquivo.read_text(encoding="utf-8")
    if INICIO_DA_DECISAO not in texto:
        return ""
    trecho = texto.split(INICIO_DA_DECISAO, 1)[1].split(FIM_DA_DECISAO, 1)[0]
    return trecho.strip()


def _sem_partes_que_mudam(texto: str) -> str:
    texto = texto.split(INICIO_DO_DESCARTE, 1)[0]
    return "\n".join(
        linha for linha in texto.splitlines() if not linha.startswith(CAMPOS_QUE_MUDAM)
    ).rstrip()


def _git(*argumentos: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *argumentos],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def _primeira_versao_no_git(arquivo: Path) -> str | None:
    """Conteúdo do arquivo no commit que o criou; ``None`` se ainda não foi commitado."""
    pasta = (
        arquivo.parent.parent if arquivo.parent.name == ENCERRADAS else arquivo.parent
    )
    caminhos = [
        (pasta / arquivo.name).relative_to(RAIZ).as_posix(),
        (pasta / ENCERRADAS / arquivo.name).relative_to(RAIZ).as_posix(),
    ]
    linhas = _git(
        "log", "--diff-filter=A", "--format=%H", "--name-only", "--", *caminhos
    ).stdout.split()
    if len(linhas) < 2:
        return None
    commit, caminho = linhas[-2], linhas[-1]
    resultado = _git("show", f"{commit}:{caminho}")
    return resultado.stdout if resultado.returncode == 0 else None


def _link(decisao: Decisao, de: str = "") -> str:
    """Caminho da decisão visto do índice (``de=""``) ou de uma página de assunto."""
    caminho = (
        f"{ENCERRADAS}/{decisao.arquivo.name}"
        if decisao.encerrada
        else decisao.arquivo.name
    )
    return f"{de}{caminho}"


def gerar_indice(decisoes: list[Decisao]) -> str:
    """O índice: os assuntos, o que vale hoje por tipo e o histórico do que não vale mais."""
    linhas = [
        "# Decisões",
        "",
        f"{AVISO_DE_GERADO} Regras: skill [`decisao`](../../.agents/skills/decisao/SKILL.md) "
        "e [`.agents/rules/decisoes.md`](../../.agents/rules/decisoes.md).",
        "",
    ]
    valendo = [d for d in decisoes if d.status == "valendo"]
    por_assunto = {
        assunto: [d for d in valendo if assunto in d.assuntos] for assunto in ASSUNTOS
    }
    if any(por_assunto.values()):
        linhas.extend(
            (
                "## Por assunto",
                "",
                "Cada página traz o texto das decisões que valem naquele assunto.",
                "",
            )
        )
        for assunto, rotulo in ASSUNTOS.items():
            quantas = len(por_assunto[assunto])
            if quantas:
                plural = "decisão" if quantas == 1 else "decisões"
                linhas.append(
                    f"- [{rotulo}]({PAGINAS_DE_ASSUNTO}/{assunto}.md) · {quantas} {plural}"
                )
        linhas.append("")
    linhas.extend(("## Decisões que valem hoje", ""))
    if not valendo:
        linhas.extend(("Nenhuma decisão registrada ainda.", ""))
    for tipo, rotulo in TIPOS.items():
        do_tipo = [d for d in valendo if tipo in d.tipos]
        if not do_tipo:
            continue
        linhas.extend((f"### {rotulo}", ""))
        for d in do_tipo:
            outros = [TIPOS[t].lower() for t in d.tipos if t != tipo and t in TIPOS]
            extra = f" (também: {', '.join(outros)})" if outros else ""
            linhas.append(f"- [{d.codigo}]({_link(d)}) {d.titulo}{extra}")
        linhas.append("")
    historico = [d for d in decisoes if d.status != "valendo"]
    if historico:
        linhas.extend(
            (
                "## Histórico (não valem mais)",
                "",
                f"Em [`{ENCERRADAS}/`]({ENCERRADAS}/). Valem só para entender o caminho até a decisão de hoje.",
                "",
            )
        )
        for d in historico:
            if d.status == "substituida" and d.substituido_por:
                motivo = f"substituída pela DEC-{d.substituido_por:04d}"
            else:
                motivo = "descartada"
            linhas.append(f"- [{d.codigo}]({_link(d)}) {d.titulo}: {motivo}")
        linhas.append("")
    return "\n".join(linhas)


def _secao_das_etapas(etapas: list[Etapa]) -> list[str]:
    """A tabela das etapas do plano principal que mexem no assunto, na ordem de execução."""
    if not etapas:
        return []
    plano = plano_com_etapas()
    origem = (
        Path(os.path.relpath(plano, PASTA / PAGINAS_DE_ASSUNTO)).as_posix()
        if plano
        else None
    )
    linhas = [
        "## Etapas do plano neste assunto",
        "",
        "O que já foi feito e o que ainda vai mudar neste assunto, na ordem de execução"
        + (f" do [plano com etapas]({origem})." if origem else "."),
        "",
        "| Ordem | Etapa | Nome | Situação | Plano da etapa |",
        "| --- | --- | --- | --- | --- |",
    ]
    for etapa in sorted(etapas, key=lambda e: e.ordem):
        link = (
            f"[{Path(etapa.plano).stem.split('_', 1)[0]}]"
            f"({Path(os.path.relpath(RAIZ / etapa.plano, PASTA / PAGINAS_DE_ASSUNTO)).as_posix()})"
            if etapa.plano
            else "-"
        )
        linhas.append(
            f"| {etapa.ordem or '-'} | {etapa.numero} | {etapa.nome} | {etapa.situacao or '-'} | {link} |"
        )
    linhas.append("")
    return linhas


def gerar_paginas_de_assunto(
    decisoes: list[Decisao], etapas: list[Etapa] | None = None
) -> dict[str, str]:
    """Uma página por assunto que tem decisão valendo ou etapa do plano principal."""
    etapas = etapas or []
    paginas = {}
    for assunto, rotulo in ASSUNTOS.items():
        do_assunto = [
            d for d in decisoes if d.status == "valendo" and assunto in d.assuntos
        ]
        etapas_do_assunto = [e for e in etapas if assunto in e.assuntos]
        if not do_assunto and not etapas_do_assunto:
            continue
        linhas = [
            f"# {rotulo}",
            "",
            f"{AVISO_DE_GERADO} As etapas que mexem neste assunto e as decisões "
            "que valem hoje nele; as decisões que não valem mais estão no histórico "
            "do [índice](../README.md).",
            "",
            *_secao_das_etapas(etapas_do_assunto),
        ]
        for d in do_assunto:
            outros = [
                ASSUNTOS[a].lower()
                for a in d.assuntos
                if a != assunto and a in ASSUNTOS
            ]
            tambem = f" · também em: {', '.join(outros)}" if outros else ""
            linhas.extend(
                (
                    f"## {d.codigo} · {d.titulo}",
                    "",
                    f"[Arquivo da decisão]({_link(d, '../')}) · decidida em {d.decidido_em}{tambem}",
                    "",
                    texto_da_decisao(d.arquivo),
                    "",
                )
            )
        paginas[f"{assunto}.md"] = "\n".join(linhas)
    return paginas


def _local_certo(decisao: Decisao) -> str | None:
    if decisao.status == "valendo" and decisao.encerrada:
        return f"{decisao.arquivo.name}: valendo, mas está em {ENCERRADAS}/; mova para decisoes/"
    if decisao.status in {"substituida", "descartada"} and not decisao.encerrada:
        return f"{decisao.arquivo.name}: {decisao.status}, mas está fora de {ENCERRADAS}/; mova com git mv"
    return None


def problemas(
    pasta: Path = PASTA,
    *,
    conferir_git: bool = True,
    etapas: list[Etapa] | None = None,
) -> list[str]:
    """Lista cada regra quebrada; vazia quando tudo está certo."""
    if etapas is None:
        etapas = etapas_do_plano_principal() if pasta == PASTA else []
    encontrados = problemas_das_etapas(etapas)
    decisoes: dict[int, Decisao] = {}
    for arquivo in arquivos(pasta):
        decisao = ler(arquivo)
        if decisao is None:
            encontrados.append(
                f"{arquivo.name}: nome fora do padrão DEC-NNNN_assunto.md"
            )
            continue
        if decisao.numero in decisoes:
            encontrados.append(f"{arquivo.name}: número {decisao.codigo} repetido")
        decisoes[decisao.numero] = decisao
        for campo in CAMPOS_OBRIGATORIOS:
            if campo not in decisao.campos:
                encontrados.append(
                    f"{arquivo.name}: falta o campo {campo} no cabeçalho"
                )
        if not decisao.tipos or set(decisao.tipos) - set(TIPOS):
            encontrados.append(f"{arquivo.name}: tipo deve ser {', '.join(TIPOS)}")
        if decisao.status not in STATUS:
            encontrados.append(
                f"{arquivo.name}: status deve ser {', '.join(sorted(STATUS))}"
            )
        if decisao.status == "valendo" and not decisao.assuntos:
            encontrados.append(
                f"{arquivo.name}: falta o campo assuntos (um a três, da lista ASSUNTOS)"
            )
        desconhecidos = set(decisao.assuntos) - set(ASSUNTOS)
        if desconhecidos:
            encontrados.append(
                f"{arquivo.name}: assunto fora da lista: {', '.join(sorted(desconhecidos))}; "
                "assunto novo entra em ASSUNTOS, no decisoes.py"
            )
        if len(decisao.assuntos) > 3:
            encontrados.append(f"{arquivo.name}: no máximo três assuntos")
        local = _local_certo(decisao)
        if local:
            encontrados.append(local)
        texto = arquivo.read_text(encoding="utf-8")
        if decisao.status == "descartada" and INICIO_DO_DESCARTE not in texto:
            encontrados.append(
                f"{arquivo.name}: descartada sem a seção ## Descarte com o motivo"
            )
        if decisao.status == "valendo" and decisao.substituido_por:
            encontrados.append(f"{arquivo.name}: valendo, mas aponta uma substituta")
        if conferir_git:
            original = _primeira_versao_no_git(arquivo)
            if original is not None and _sem_partes_que_mudam(
                original
            ) != _sem_partes_que_mudam(texto):
                encontrados.append(
                    f"{arquivo.name}: decisão editada depois de decidida; "
                    "crie uma nova que a substitua"
                )
    for decisao in decisoes.values():
        nome = decisao.arquivo.name
        if decisao.status == "substituida":
            substituta = decisoes.get(decisao.substituido_por or 0)
            if substituta is None:
                encontrados.append(f"{nome}: substituida sem substituido_por válido")
            elif decisao.numero not in substituta.substitui:
                encontrados.append(
                    f"{nome}: {substituta.codigo} não a lista em substitui"
                )
        for numero in decisao.substitui:
            antiga = decisoes.get(numero)
            if antiga is None:
                encontrados.append(
                    f"{nome}: substitui DEC-{numero:04d}, que não existe"
                )
            elif (
                antiga.status != "substituida"
                or antiga.substituido_por != decisao.numero
            ):
                encontrados.append(
                    f"{nome}: DEC-{numero:04d} precisa de status substituida "
                    f"e substituido_por: {decisao.codigo}"
                )
    if pasta.exists():
        ordenadas = sorted(decisoes.values(), key=lambda d: d.numero)
        indice = pasta / INDICE
        if not indice.exists() or indice.read_text(encoding="utf-8") != gerar_indice(
            ordenadas
        ):
            encontrados.append(
                "README.md: índice desatualizado; rode decisoes.py indice"
            )
        esperadas = gerar_paginas_de_assunto(ordenadas, etapas)
        pasta_das_paginas = pasta / PAGINAS_DE_ASSUNTO
        existentes = (
            {p.name: p for p in pasta_das_paginas.glob("*.md")}
            if pasta_das_paginas.exists()
            else {}
        )
        if set(existentes) != set(esperadas) or any(
            existentes[nome].read_text(encoding="utf-8") != conteudo
            for nome, conteudo in esperadas.items()
            if nome in existentes
        ):
            encontrados.append(
                f"{PAGINAS_DE_ASSUNTO}/: páginas de assunto desatualizadas; rode decisoes.py indice"
            )
    if pasta == PASTA:
        achadas, a_revisar = citacoes_de_encerradas(pasta)
        for citacao in achadas:
            encontrados.append(
                f"{citacao.arquivo}:{citacao.linha}: cita decisão encerrada; troque pela "
                f"que vale ({citacao.vigente.codigo}) com decisoes.py citacoes trocar"
            )
        for caminho, linhas in a_revisar.items():
            encontrados.append(
                f"{caminho}: {len(linhas)} linha(s) citam decisão encerrada e pedem "
                "revisão à mão (decisoes.py citacoes)"
            )
    return sorted(set(encontrados))


CITACAO = re.compile(r"(?:encerradas/)?DEC-(\d{4})(?:_[a-z0-9_]+\.md)?")
ONDE_A_CITACAO_E_HISTORIA = (
    ".metadocs/decisoes/",
    ".metadocs/implemented/",
    ".metadocs/auditorias/",
    ".metadocs/postmortem/",
    ".metadocs/reunioes/",
    ".metadocs/insights/",
    "migrations/",
    "HISTORY.md",
)
ARQUIVOS_COM_CITACAO_DE_PROPOSITO = (
    ".agents/skills/decisao/tests/test_decisoes.py",
)
SECAO_QUE_CONTA_A_HISTORIA = re.compile(
    r"^#+ .*(Diário|Origem|Revisão de|Revisão do começo|O que muda no corpo|"
    r"Perguntas para o revisor)",
    re.IGNORECASE,
)
LINHA_QUE_CONTA_A_TROCA = re.compile(r"virou|revogad", re.IGNORECASE)
TROCA_CONTADA = re.compile(
    r"(?:substitui|substituiu|substitui\s+para|no lugar d[ao]|que juntou|que inclui)"
    r"\s+(?:a\s+)?DEC-\d{4}(?:\s+e\s+(?:a\s+)?DEC-\d{4})?"
)
JUNTA_A_MESMA_DECISAO = re.compile(r"(DEC-\d{4})(?: e |, )\1(?!\d)")
EXTENSOES_COM_CITACAO = (".md", ".py", ".sql", ".html", ".toml", ".txt")


@dataclass(frozen=True)
class Citacao:
    """Uma citação de decisão encerrada, onde está e a decisão que vale hoje."""

    arquivo: str
    linha: int
    texto: str
    vigente: Decisao


def _vigente(numero: int, decisoes: dict[int, Decisao]) -> Decisao | None:
    """Segue a cadeia de substituições até a decisão que vale; ``None`` se não houver."""
    vistos: set[int] = set()
    atual = decisoes.get(numero)
    while atual is not None and atual.encerrada:
        if atual.substituido_por is None or atual.numero in vistos:
            return None
        vistos.add(atual.numero)
        atual = decisoes.get(atual.substituido_por)
    return atual


def _arquivos_do_git() -> list[str]:
    saida = _git("ls-files", "-z", "--cached", "--others", "--exclude-standard").stdout
    return [a for a in saida.split("\0") if a]


def _linhas_que_contam_a_historia(linhas: list[str]) -> set[int]:
    """Números (de 1) das linhas dentro de seção que conta a história."""
    historia, dentro = set(), False
    for numero, linha in enumerate(linhas, 1):
        if linha.startswith("#"):
            dentro = bool(SECAO_QUE_CONTA_A_HISTORIA.match(linha))
        if dentro:
            historia.add(numero)
    return historia


def _troca_na_linha(linha: str, decisoes: dict[int, Decisao]) -> str:
    """A linha com cada citação de decisão encerrada trocada pela que vale hoje."""
    protegidos = [m.span() for m in TROCA_CONTADA.finditer(linha)]

    def trocar(achado: re.Match) -> str:
        if any(a <= achado.start() < b for a, b in protegidos):
            return achado.group(0)
        numero = int(achado.group(1))
        antiga = decisoes.get(numero)
        if antiga is None or not antiga.encerrada:
            return achado.group(0)
        vigente = _vigente(numero, decisoes)
        if vigente is None:
            return achado.group(0)
        com_arquivo = achado.group(0).endswith(".md")
        return vigente.arquivo.name if com_arquivo else vigente.codigo

    nova = CITACAO.sub(trocar, linha)
    nova = JUNTA_A_MESMA_DECISAO.sub(r"\1", nova)
    return nova


def citacoes_de_encerradas(
    pasta: Path = PASTA,
) -> tuple[list[Citacao], dict[str, list[str]]]:
    """As citações a trocar e, por arquivo, as linhas que pedem olho humano."""
    decisoes = {d.numero: d for d in (ler(a) for a in arquivos(pasta)) if d}
    achadas: list[Citacao] = []
    a_revisar: dict[str, list[str]] = {}
    for caminho in _arquivos_do_git():
        if not caminho.endswith(EXTENSOES_COM_CITACAO):
            continue
        if caminho.startswith(ONDE_A_CITACAO_E_HISTORIA) or (
            caminho in ARQUIVOS_COM_CITACAO_DE_PROPOSITO
        ):
            continue
        arquivo = RAIZ / caminho
        try:
            linhas = arquivo.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        historia = _linhas_que_contam_a_historia(linhas)
        for numero, linha in enumerate(linhas, 1):
            if numero in historia or not CITACAO.search(linha):
                continue
            protegidos = [m.span() for m in TROCA_CONTADA.finditer(linha)]
            encerradas = [
                v
                for m in CITACAO.finditer(linha)
                if not any(a <= m.start() < b for a, b in protegidos)
                if (d := decisoes.get(int(m.group(1)))) is not None and d.encerrada
                if (v := _vigente(d.numero, decisoes)) is not None
            ]
            if not encerradas:
                continue
            if LINHA_QUE_CONTA_A_TROCA.search(linha):
                a_revisar.setdefault(caminho, []).append(
                    f"{numero}: {linha.strip()[:140]}"
                )
                continue
            nova = _troca_na_linha(linha, decisoes)
            if nova != linha:
                achadas.append(
                    Citacao(caminho, numero, linha.strip()[:140], encerradas[0])
                )
    return achadas, a_revisar


def trocar_citacoes(pasta: Path = PASTA) -> int:
    """Grava a troca nas linhas sem ambiguidade; devolve quantas linhas mudaram."""
    decisoes = {d.numero: d for d in (ler(a) for a in arquivos(pasta)) if d}
    achadas, _ = citacoes_de_encerradas(pasta)
    por_arquivo: dict[str, set[int]] = {}
    for citacao in achadas:
        por_arquivo.setdefault(citacao.arquivo, set()).add(citacao.linha)
    mudadas = 0
    for caminho, numeros in por_arquivo.items():
        arquivo = RAIZ / caminho
        bruto = arquivo.read_bytes().decode("utf-8")
        fim_de_linha = "\r\n" if "\r\n" in bruto else "\n"
        linhas = bruto.split(fim_de_linha)
        for numero in numeros:
            linhas[numero - 1] = _troca_na_linha(linhas[numero - 1], decisoes)
            mudadas += 1
        arquivo.write_bytes(fim_de_linha.join(linhas).encode("utf-8"))
    return mudadas


PASTAS_DE_CODIGO = ("src/", "app/", "tests/", "scripts/", "tools/")


def codigo_que_a_troca_muda(pasta: Path = PASTA) -> list[str]:
    """Os arquivos de código que a troca vai mexer, para avisar quem roda os testes."""
    achadas, _ = citacoes_de_encerradas(pasta)
    return sorted(
        {c.arquivo for c in achadas if c.arquivo.startswith(PASTAS_DE_CODIGO)}
    )


AVISO_DO_CODIGO_TROCADO = (
    "A troca mexeu em código ({quantos} arquivo(s)). Rode os testes unitários "
    "antes de relatar ou commitar e gere novamente eventuais contratos derivados."
)


def escrever_indice(pasta: Path = PASTA, etapas: list[Etapa] | None = None) -> None:
    """Grava o índice e as páginas de assunto, e apaga a página de assunto vazia."""
    if etapas is None:
        etapas = etapas_do_plano_principal() if pasta == PASTA else []
    pasta.mkdir(parents=True, exist_ok=True)
    decisoes = sorted(
        (d for d in (ler(a) for a in arquivos(pasta)) if d), key=lambda d: d.numero
    )
    (pasta / INDICE).write_text(gerar_indice(decisoes), encoding="utf-8", newline="\n")
    pasta_das_paginas = pasta / PAGINAS_DE_ASSUNTO
    paginas = gerar_paginas_de_assunto(decisoes, etapas)
    if paginas:
        pasta_das_paginas.mkdir(exist_ok=True)
    if pasta_das_paginas.exists():
        for velha in pasta_das_paginas.glob("*.md"):
            if velha.name not in paginas:
                velha.unlink()
    for nome, conteudo in paginas.items():
        (pasta_das_paginas / nome).write_text(conteudo, encoding="utf-8", newline="\n")


def main() -> int:
    comando = sys.argv[1] if len(sys.argv) > 1 else "verificar"
    if comando == "proximo":
        print(f"DEC-{proximo_numero():04d}")
        return 0
    if comando == "indice":
        escrever_indice()
        print(
            f"Gravados: {(PASTA / INDICE).relative_to(RAIZ).as_posix()} e "
            f"{(PASTA / PAGINAS_DE_ASSUNTO).relative_to(RAIZ).as_posix()}/"
        )
        return 0
    if comando == "verificar":
        lista = problemas()
        for problema in lista:
            print(problema)
        print(f"{len(lista)} problema(s)" if lista else "ok")
        return 1 if lista else 0
    if comando == "citacoes":
        if "trocar" in sys.argv[2:]:
            codigo = codigo_que_a_troca_muda()
            print(f"{trocar_citacoes()} linha(s) trocadas")
            if codigo:
                print(AVISO_DO_CODIGO_TROCADO.format(quantos=len(codigo)))
            return 0
        achadas, a_revisar = citacoes_de_encerradas()
        for citacao in achadas:
            print(
                f"{citacao.arquivo}:{citacao.linha} -> {citacao.vigente.codigo}: {citacao.texto}"
            )
        for caminho, linhas in a_revisar.items():
            for linha in linhas:
                print(f"REVISAR {caminho}:{linha}")
        print(
            f"{len(achadas)} a trocar, {sum(map(len, a_revisar.values()))} a revisar à mão"
        )
        return 0
    print("Comandos: proximo, indice, verificar, citacoes [trocar]")
    return 2


if __name__ == "__main__":
    sys.exit(main())
