#!/bin/bash
# =============================================================================
# Exec Wrapper - App
# =============================================================================
# Facilitador para rodar comandos no container `app`.
# Ex: ./exec.sh npm test
# =============================================================================

if [ "$#" -eq 0 ]; then
    echo "Erro: Nenhum comando passado."
    echo "Uso: ./exec.sh <comando>"
    echo "Ex:  ./exec.sh npm test
    exit 1
fi

docker compose -f .docker/compose.yaml exec app "$@"
