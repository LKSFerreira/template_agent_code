#!/usr/bin/env bash
# =============================================================================
# Dev Script - sobe o ambiente Docker de desenvolvimento
# =============================================================================
# Uso: ./dev.sh [opções] [serviços ou argumentos do `docker compose up`]
#      ./dev.sh exec <comando>   executa um comando no serviço principal
#
# Opções:
#   --no-logs   não acompanha os logs ao final
#   --seed      executa o comando de carga inicial (DEV_SEED_COMMAND)
#   --build     repassado ao `docker compose up` (reconstrói as imagens)
#
# Configuração opcional (variáveis de ambiente ou arquivo `.env.dev`; veja `.env.dev.example`):
#   COMPOSE_PROJECT_NAME  nome do projeto Compose (padrão: nome da pasta)
#   DEV_COMPOSE_FILES     arquivos compose, separados por espaço
#                         (padrão: .docker/compose.yaml + .docker/compose.dev.yaml, se existir)
#   DEV_ENV_FILE          arquivo de variáveis do Compose (padrão: .env, se existir)
#   DEV_REQUIRED_FILES    arquivos que precisam existir antes de subir
#   DEV_APP_SERVICE       serviço principal, usado em --seed e nos logs (padrão: app)
#   DEV_LOG_SERVICES      serviços a acompanhar nos logs (padrão: todos)
#   DEV_SEED_COMMAND      comando executado no serviço principal com --seed
#   DEV_URL               endereço exibido ao final (ex.: http://localhost:3000)
#   DEV_WAIT_TIMEOUT      segundos de espera pelos serviços (padrão: 180)
# =============================================================================
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

[[ -f .env.dev ]] && { set -a; source .env.dev; set +a; }

erro() { printf 'Erro: %s\n' "$*" >&2; exit 1; }

command -v docker >/dev/null 2>&1 || erro "docker não encontrado no PATH."
docker compose version >/dev/null 2>&1 || erro "plugin 'docker compose' indisponível."

# --- Arquivos obrigatórios ---------------------------------------------------
for arquivo in ${DEV_REQUIRED_FILES:-}; do
    [[ -f "$arquivo" ]] || erro "configuração ausente: $arquivo"
done

# --- Arquivos do Compose -----------------------------------------------------
if [[ -n "${DEV_COMPOSE_FILES:-}" ]]; then
    arquivos_compose=($DEV_COMPOSE_FILES)
else
    [[ -f .docker/compose.yaml ]] || erro "arquivo .docker/compose.yaml não encontrado."
    arquivos_compose=(.docker/compose.yaml)
    [[ -f .docker/compose.dev.yaml ]] && arquivos_compose+=(.docker/compose.dev.yaml)
fi

compose=(docker compose)
env_file="${DEV_ENV_FILE:-}"
[[ -z "$env_file" && -f .env ]] && env_file=.env
[[ -n "$env_file" ]] && compose+=(--env-file "$env_file")
for arquivo in "${arquivos_compose[@]}"; do
    [[ -f "$arquivo" ]] || erro "arquivo compose não encontrado: $arquivo"
    compose+=(-f "$arquivo")
done

# --- Ambiente ----------------------------------------------------------------
if [[ -z "${COMPOSE_PROJECT_NAME:-}" ]]; then
    COMPOSE_PROJECT_NAME="$(basename "$PWD" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/_/g; s/^_+|_+$//g')"
fi
export COMPOSE_PROJECT_NAME

# IP local da rede (útil para acessar o app de outros dispositivos). Em Windows
# usa ipconfig; em Linux/macOS tenta hostname -I. Nunca interrompe o script.
if [[ -z "${HOST_IP:-}" ]]; then
    ip_local="$( (ipconfig 2>/dev/null || hostname -I 2>/dev/null || true) \
        | grep -oE '\b(192\.168\.[0-9]{1,3}\.[0-9]{1,3}|10\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3})\b' \
        | head -n 1 | tr -d '\r ' || true)"
    HOST_IP="${ip_local:-127.0.0.1}"
fi
export HOST_IP

servico_app="${DEV_APP_SERVICE:-app}"
timeout_espera="${DEV_WAIT_TIMEOUT:-180}"

# --- Subcomando: exec --------------------------------------------------------
if [[ "${1:-}" == "exec" ]]; then
    shift
    [[ $# -gt 0 ]] || erro "nenhum comando informado. Uso: ./dev.sh exec <comando>"
    exec "${compose[@]}" exec "$servico_app" "$@"
fi

# --- Argumentos --------------------------------------------------------------
acompanhar_logs=true
aplicar_seed=false
argumentos=()
for argumento in "$@"; do
    case "$argumento" in
        --no-logs) acompanhar_logs=false ;;
        --seed) aplicar_seed=true ;;
        *) argumentos+=("$argumento") ;;
    esac
done

if [[ "$aplicar_seed" == true && -z "${DEV_SEED_COMMAND:-}" ]]; then
    erro "--seed exige DEV_SEED_COMMAND (defina em .env.dev)."
fi

# --- Execução ----------------------------------------------------------------
printf '\033[0;90m[1/3] Validando configuração (projeto: %s, HOST_IP: %s)\033[0m\n' "$COMPOSE_PROJECT_NAME" "$HOST_IP"
"${compose[@]}" config --quiet

printf '\033[0;90m[2/3] Subindo containers...\033[0m\n'
"${compose[@]}" up -d --wait --wait-timeout "$timeout_espera" ${argumentos[@]+"${argumentos[@]}"}

if [[ "$aplicar_seed" == true ]]; then
    printf '\033[0;90mAplicando carga inicial...\033[0m\n'
    "${compose[@]}" exec -T "$servico_app" sh -c "$DEV_SEED_COMMAND"
fi

printf '\033[0;90m[3/3] Status\033[0m\n'
"${compose[@]}" ps
[[ -n "${DEV_URL:-}" ]] && printf '\nDesenvolvimento local: %s\n' "$DEV_URL"

if [[ "$acompanhar_logs" == true ]]; then
    printf '\033[1;35mAcompanhando logs (Ctrl+C para sair; os containers continuam ativos)\033[0m\n'
    "${compose[@]}" logs -f ${DEV_LOG_SERVICES:-}
fi
