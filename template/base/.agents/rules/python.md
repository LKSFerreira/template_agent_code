---
trigger: model_decision
description: Python rules for uv dependency management, modern typing, and RST docstrings.
---

# Python Rules

This file defines the Python-specific rules for this project.

## Language Boundary

English in this file is instruction-only. Unless the user explicitly requests another language, produce responses, documentation, code comments, error messages, and user-facing text in Brazilian Portuguese (pt-BR). Use pt-BR for domain-specific Python names, subject to the global code rules.

## 1: Dependency Management with `uv`
This project uses **uv** (Astral) as its standard package and environment manager.

**Execution Rules:**
- Use `uv` EXCLUSIVELY for packages, virtual environments, and execution.
- **NEVER** use `pip`, `virtualenv`, or `poetry` directly.
- Do **not** edit `pyproject.toml` manually to add dependencies.

**Standard Commands:**
```bash
# Adicionar lib de produção
uv add numpy

# Adicionar lib de desenvolvimento
uv add --dev pytest

# Rodar script
uv run python caminho/do/script.py

# Rodar testes
uv run pytest
```

## 1.1: Dev Container Environment
In Docker, `uv` is already configured. The Dockerfile handles initial installation (`uv sync`).

**Commands in the Container:**
```bash
# Se precisar adicionar algo rápido (mas idealmente use uv add fora e rebuilde)
uv add pacote
```

## 2: Code and Typing Standard (Type Hints)
- **Modern typing (Python 3.10+)**: Use built-in types (`list`, `dict`, `tuple`) instead of importing them from `typing`.
- **Unions**: Use the `|` operator (for example, `str | None` instead of `Optional`).
- **Linting/formatting**: Follow PEP 8. Assume **Ruff** (also by Astral) for formatting and linting when suggesting style corrections.

## 3: Documentation Standard (Docstrings)

Agents MUST strictly follow the Sphinx-standard **ReStructuredText (RST)** format. Write docstrings in pt-BR unless the user explicitly requests another language.

**Why this exact format:** it is the one the VS Code hover (Pylance) renders well. Double backticks (``code``), the literal block with `::` (rendered with color), and `.. note::` appear formatted. For examples, prefer the literal block (`Exemplo de uso::` followed by indented lines), which the hover colors, instead of `.. code-block:: text`, which renders without color. Markdown, `\f`, and single backticks do **not** render in the hover. If the project's IDE or tooling differs, test the hover before changing this standard.

**Required Structure:**
1. **Summary**: one sentence about what the function or class does.
2. **Details (optional)**: business rules and validations. Inline code with **double backticks** (``value``).
3. **Example (optional, when it helps)**: a **literal block**, that is, a line ending in `::` followed by indented lines. Do **not** use `.. code-block::`.
4. **Notes (optional)**: `.. note::` or `.. warning::`. Observed in the hover: plain text right after a literal block sticks to the "Full name" line; ending with a note avoids that.
5. **Typing**: *type hints* are required for arguments and return values.

**Literal block label:** the line that opens the example ends in `::` and says what the example shows.

| Example of | Label |
| --- | --- |
| Python code | `Exemplo de uso::` |
| Terminal command (`shell`, `bash`) | `Exemplo de execução::` |
| HTTP request or plain text | `Exemplo de chamada::` |
| A specific case | The text itself, without bold: `Como usar (em produção)::` |

- **Forbidden:** a bold label on its own line (`**Exemplo:**`) and the `.. code-block::` directive.
- **Recommended guard test:** a test that walks the project's docstrings and fails when it finds either of the two forbidden patterns. A rule that can be checked mechanically should not depend on memory.

**HTTP routes (two texts, two audiences):** frameworks that generate OpenAPI documentation (for example, FastAPI) read Markdown and show raw RST. In every route:
- The **public** text (Swagger/OpenAPI) goes in the decorator: `summary=`, `description=` (Markdown), and `responses=`. Document parameters with `Annotated[..., Query(description=...)]` in named types, so the signature stays short (the hover shows the signature before the docstring).
- The function docstring stays in RST, aimed at whoever **maintains** the code.
- Never rely on the docstring as the Swagger source and never use `\f`. A guard test should fail if RST leaks into the public text, if a route decorator lacks `summary`, `description`, and `responses`, or if the public text cites internal planning codes.
- Public text only with what the code proves: each code in `responses` matches a `raise HTTPException`, an authentication dependency, or a rule of the service called by the route.

**Canonical template:**
```python
class GerenciadorUsuarios:
    """Gerencia operações de usuários com validações.

    Uma descrição mais longa pode explicar o contexto e as regras de negócio.

    Exemplo de uso::

        gerenciador = GerenciadorUsuarios("MeuApp")
        usuario = gerenciador.criar_usuario("lucas@email.com", "Lucas", 25)

    .. note::
       Esta classe não persiste dados.
    """

    def criar_usuario(
        self, email: str, nome: str, idade: int, tags: list | None = None
    ) -> dict:
        """Cria e valida um novo usuário no sistema.

        O email deve conter ``@`` e a idade estar entre 18 e 120 anos.

        Exemplo de uso::

            usuario = gerenciador.criar_usuario("joao@exemplo.com", "João Silva", 30)

        .. note::
           Lança ``ValueError`` se a idade estiver fora do intervalo.
        """
        ...
```

**HTTP route template** (public text in the decorator, RST docstring for the IDE):
```python
@router.get(
    "/{pedido_id}",
    summary="Consultar um pedido",
    description="Texto público em **Markdown**: vai para o Swagger.",
    responses={404: {"description": "Pedido não encontrado."}},
)
def consultar_pedido(pedido_id: IdentificadorPedido) -> PedidoResposta:
    """Devolve os dados de um pedido já confirmado.

    Se o pedido não existir, levanta ``HTTPException`` com status 404.

    Exemplo de chamada::

        GET /api/v1/pedidos/123

    .. note::
       A autorização é verificada pela dependência da rota.
    """
```
