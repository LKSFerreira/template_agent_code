#!/usr/bin/env bash
# Exemplo de script de preparação de uma skill.
# Regras: ser idempotente, falhar cedo (set -e), imprimir o motivo da falha e
# não alterar nada fora do escopo da skill.
set -euo pipefail

command -v git >/dev/null 2>&1 || { echo "Erro: git não encontrado no PATH." >&2; exit 1; }

echo "Ambiente pronto."
