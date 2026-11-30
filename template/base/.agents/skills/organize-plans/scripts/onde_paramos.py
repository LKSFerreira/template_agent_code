"""Atualiza o "Onde paramos" e o Diário do plano com etapas, de uma vez (regra 7).

Uso::

    python .agents/skills/organize-plans/scripts/planos.py onde-paramos \\
        --situacao "a Parte 3 do IP-0012 está feita, sem commit." \\
        --proximo-passo "a revisão e o commit da Parte 3." \\
        --diario "Etapa 3, Parte 3 do [IP-0012](IP-0012_autenticacao.md) · o que foi feito."

Só muda o que foi pedido: a frase de "Atualizado em", a primeira linha de cada
campo (a lista embaixo de "Em andamento" fica) e uma entrada nova no topo do
Diário, com a mesma data. Recusa sem gravar nada quando o pedido é ambíguo ou o
resultado quebraria o painel: campo ausente ou repetido, texto vazio ou com quebra
de linha, data anterior à do Diário, a mesma entrada repetida, e o arquivo que o
``verificar`` passaria a recusar. Grava sempre com fim de linha LF.
"""

import argparse
import difflib
import re
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

FUSO_LOCAL = ZoneInfo("America/Sao_Paulo")
SECAO_ONDE_PARAMOS = re.compile(r"^### Onde paramos\s*$", re.M)
SECAO_DIARIO = re.compile(r"^## (?:\d+\.\s*)?Diário de execução\s*$", re.M)
ATUALIZADO_EM = re.compile(r"^Atualizado em (\d{4}-\d{2}-\d{2}): ?(.*)$", re.M)
ENTRADA_DO_DIARIO = re.compile(r"^- \*\*(\d{4}-\d{2}-\d{2})\*\* · ", re.M)
# O nome que aparece no plano, por campo do comando.
CAMPOS = {
    "em_andamento": ("Em andamento",),
    "proximo_passo": ("Próximo passo exato",),
    "bloqueios": ("Bloqueios",),
    "esperando": ("Esperando resposta", "Esperando o fundador"),
}


class PedidoRecusadoError(ValueError):
    """O pedido não pode ser aplicado sem risco; nada foi gravado."""


def _texto_de_uma_linha(nome: str, texto: str) -> str:
    texto = texto.strip()
    if not texto:
        raise PedidoRecusadoError(f"{nome}: o texto está vazio.")
    if "\n" in texto or "\r" in texto:
        raise PedidoRecusadoError(
            f"{nome}: o texto tem quebra de linha e quebraria a lista; escreva numa linha."
        )
    return texto


def _fim_da_secao(texto: str, inicio: int) -> int:
    seguinte = re.compile(r"^#{2,3} ", re.M).search(texto, inicio)
    return seguinte.start() if seguinte else len(texto)


def atualizar(
    texto: str,
    *,
    data: date,
    diario: str,
    situacao: str | None = None,
    campos: dict[str, str] | None = None,
) -> str:
    """O texto do plano com o "Onde paramos" e o Diário atualizados.

    Exemplo de uso::

        novo = atualizar(texto, data=date(2026, 11, 30),
                         diario="Etapa 3 · a Parte 3 feita.",
                         campos={"proximo_passo": "o commit da Parte 3."})

    .. note::
       Pedido ambíguo ou perigoso dá ``PedidoRecusadoError``, sem mudar nada.
    """
    texto = texto.replace("\r\n", "\n")
    dia = data.isoformat()
    diario = _texto_de_uma_linha("diário", diario)
    if " · " not in diario:
        raise PedidoRecusadoError(
            "diário: use o formato 'Etapa N, Parte M do [IP-NNNN](...) · o que foi feito'."
        )
    inicio = SECAO_ONDE_PARAMOS.search(texto)
    if inicio is None:
        raise PedidoRecusadoError("O plano não tem a seção '### Onde paramos'.")
    comeco, fim = inicio.end(), _fim_da_secao(texto, inicio.end())
    secao = texto[comeco:fim]

    atualizado = list(ATUALIZADO_EM.finditer(secao))
    if len(atualizado) != 1:
        raise PedidoRecusadoError(
            "Onde paramos: esperava uma linha 'Atualizado em AAAA-MM-DD:', achei "
            f"{len(atualizado)}."
        )
    frase = (
        _texto_de_uma_linha("situação", situacao)
        if situacao is not None
        else atualizado[0].group(2)
    )
    secao = (
        secao[: atualizado[0].start()]
        + f"Atualizado em {dia}: {frase}"
        + secao[atualizado[0].end() :]
    )

    for chave, novo in (campos or {}).items():
        if chave not in CAMPOS:
            raise PedidoRecusadoError(f"Campo desconhecido: {chave}.")
        rotulos = CAMPOS[chave]
        achadas = []
        rotulo_encontrado = rotulos[0]
        for rotulo in rotulos:
            linha = re.compile(rf"^- \*\*{re.escape(rotulo)}:\*\* .*$", re.M)
            correspondencias = list(linha.finditer(secao))
            if correspondencias:
                achadas.extend(correspondencias)
                rotulo_encontrado = rotulo
        if len(achadas) != 1:
            raise PedidoRecusadoError(
                f"Onde paramos: esperava um campo '{rotulos[0]}', achei {len(achadas)}."
            )
        novo = _texto_de_uma_linha(rotulo_encontrado, novo)
        secao = (
            secao[: achadas[0].start()]
            + f"- **{rotulo_encontrado}:** {novo}"
            + secao[achadas[0].end() :]
        )
    texto = texto[:comeco] + secao + texto[fim:]

    titulo = SECAO_DIARIO.search(texto)
    if titulo is None:
        raise PedidoRecusadoError("O plano não tem a seção do Diário de execução.")
    corpo = texto[titulo.end() : _fim_da_secao(texto, titulo.end())]
    entradas = list(ENTRADA_DO_DIARIO.finditer(corpo))
    entrada = f"- **{dia}** · {diario}"
    if entradas:
        mais_nova = max(achada.group(1) for achada in entradas)
        if dia < mais_nova:
            raise PedidoRecusadoError(
                f"A data {dia} é anterior à entrada mais nova do Diário ({mais_nova})."
            )
        primeira = corpo[entradas[0].start() :].split("\n", 1)[0]
        if primeira == entrada:
            raise PedidoRecusadoError(
                "Essa entrada já está no topo do Diário; nada foi gravado."
            )
        posicao = titulo.end() + entradas[0].start()
    else:
        posicao = titulo.end() + len(corpo.rstrip("\n")) + 1
        entrada = "\n" + entrada
    return texto[:posicao] + entrada + "\n" + texto[posicao:]


def hoje() -> date:
    """A data de hoje no fuso de São Paulo."""
    return datetime.now(FUSO_LOCAL).date()


def executar(
    argumentos: list[str],
    resolver_arquivo_padrao,
    verificar,
) -> int:
    """O comando ``onde-paramos`` de ``planos.py``.

    ``resolver_arquivo_padrao`` pode ser um ``Path`` ou uma função sem argumentos
    que devolve o ``Path`` do plano com painel ``## Progresso``.
    ``verificar(arquivo)`` devolve os problemas do painel; o comando desfaz a
    gravação se ela criar problema novo.
    """
    leitor = argparse.ArgumentParser(prog="planos.py onde-paramos")
    leitor.add_argument("--arquivo", type=Path, default=None)
    leitor.add_argument("--data", type=date.fromisoformat, default=None)
    leitor.add_argument("--diario", required=True)
    leitor.add_argument("--situacao")
    for chave in CAMPOS:
        leitor.add_argument(
            f"--{chave.replace('_', '-')}",
            dest=chave,
            required=chave == "proximo_passo",
        )
    leitor.add_argument(
        "--simular", action="store_true", help="mostra a diferença sem gravar"
    )
    opcoes = leitor.parse_args(argumentos)
    try:
        arquivo: Path = (
            opcoes.arquivo
            if opcoes.arquivo is not None
            else (
                resolver_arquivo_padrao()
                if callable(resolver_arquivo_padrao)
                else resolver_arquivo_padrao
            )
        )
    except PedidoRecusadoError as erro:
        print(f"Recusado: {erro}")
        return 1
    original = arquivo.read_bytes().decode("utf-8")
    campos = {chave: getattr(opcoes, chave) for chave in CAMPOS}
    try:
        novo = atualizar(
            original,
            data=opcoes.data or hoje(),
            diario=opcoes.diario,
            situacao=opcoes.situacao,
            campos={
                chave: valor for chave, valor in campos.items() if valor is not None
            },
        )
    except PedidoRecusadoError as erro:
        print(f"Recusado: {erro}")
        return 1
    if opcoes.simular:
        print(
            "".join(
                difflib.unified_diff(
                    original.replace("\r\n", "\n").splitlines(keepends=True),
                    novo.splitlines(keepends=True),
                    fromfile="antes",
                    tofile="depois",
                )
            )
        )
        return 0
    antes = set(verificar(arquivo))
    arquivo.write_bytes(novo.encode("utf-8"))
    novos = [problema for problema in verificar(arquivo) if problema not in antes]
    if novos:
        arquivo.write_bytes(original.encode("utf-8"))
        print(
            "Recusado: a gravação criaria problema no painel; o arquivo voltou como era."
        )
        for problema in novos:
            print(f"  {problema}")
        return 1
    print(
        f"Gravado: {arquivo.name} (Onde paramos e Diário com a data {(opcoes.data or hoje()).isoformat()})."
    )
    return 0
