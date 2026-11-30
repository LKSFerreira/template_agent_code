---
trigger: model_decision
description: Rules for using Docker Compose in projects generated from this template.
---

# Docker Rules

- Use `.docker/compose.yaml` as the default Compose file.
- Use `bash dev.sh` to start the environment when that script exists. Customize it through `.env.dev` (see the variables documented in the script header), not by editing the script.
- Use `bash dev.sh exec <comando>` to run commands in the `app` service.
- Do not install dependencies on the host when the project has a configured Docker environment.
- Keep standard service names such as `app` and `database` unless the stack requires more specific names.
- Do not version `.env`; keep `.env.example` as the safe reference.
- Store Docker templates in `.agents/templates/.docker/`.
- Keep Compose files inside `.docker/`; never place a Compose file at the repository root.

## Environment management

- Start the local environment with `./dev.sh`. Rebuild images with `./dev.sh --build` after structural changes (operating system packages or system libraries installed in the Dockerfile).
- `dev.sh` exports `HOST_IP` with the machine's local network address. To receive external webhooks locally, expose the local API through a tunnel (for example, Cloudflare Tunnel with `cloudflared`) over HTTPS.

## Dockerfile and Compose standards

- **Multi-stage targets:** `dev` for development with hot reload (the Compose file overrides the generic `CMD`) and `prod` for production without reload.
- **Dependency isolation:** use an anonymous volume for the dependency folder (`/app/node_modules`, `/app/.venv`) so the host's folder is never mixed with the container's.
- **Environment variables:** use `env_file` (`.env`, plus an optional features file). Never embed secrets in the image.
