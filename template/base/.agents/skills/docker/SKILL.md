---
name: docker
alias: ambiente_docker
description: Manages setup, configuration, and maintenance of Docker Compose development environments using official repository templates.
tags: [docker, compose, container, devcontainer, infrastructure, environment]
triggers: ["sobe o docker", "configura docker", "compose", "container", "docker"]
---

# Purpose

Use this skill whenever setting up Docker environments, creating or refining `.docker/compose.yaml`, configuring stack-specific Dockerfiles, or troubleshooting containerized workflows.

## Language Boundary (Mandatory)

Instructions in this file are in English solely for internal agent control. All user interaction, explanations, status reports, and script comments MUST remain strictly in Brazilian Portuguese (`pt-BR`).

# Prerequisites

1. Identify the active tech stack from `LINGUAGEM_PROJETO` or workspace files.
2. Locate official templates in `.agents/templates/.docker/`.

# Execution Workflow

1. **Scaffold Container Directory:**
   - Ensure the `.docker/` directory exists at the repository root.
   - Copy the appropriate template Dockerfile from `.agents/templates/.docker/` into `.docker/`.
   - Never build a Dockerfile from scratch if a pre-existing repository template matches the stack.

2. **Configure Compose Services:**
   - Generate or adjust `.docker/compose.yaml` using canonical service names:
     - `app`: Main application service;
     - `database`: PostgreSQL service (when persistence is required).
   - Ensure volume mounts preserve local source-code synchronization.

3. **Configure Environment Variables:**
   - Copy `.agents/templates/.docker/.env.example` to the root `.env.example`.
   - NEVER commit `.env`; ensure `.env` is listed in `.gitignore`.

4. **Verify Shell Scripts:**
   - `dev.sh` (copied from `.agents/templates/.docker/dev.sh`) validates the compose config, starts the services with `up -d --wait`, shows status, and follows logs. Project-specific behavior (compose files, seed command, URL, log services) is set in `.dev.env`, never by editing the script. See the header of `dev.sh` for all variables.
   - `dev.sh exec <command>` runs commands inside the main service (`app` by default, `DEV_APP_SERVICE` to override). There is no separate `exec.sh`.

5. **Validate Setup:**
   - Run `docker compose -f .docker/compose.yaml config` to validate compose syntax.

# Canonical Commands

```bash
# Start container environment
bash dev.sh

# Rebuild containers
bash dev.sh --build

# Start without following logs / apply initial data (needs DEV_SEED_COMMAND in .dev.env)
bash dev.sh --no-logs
bash dev.sh --seed

# Run command inside application container
bash dev.sh exec <command>

# Validate compose configuration
docker compose -f .docker/compose.yaml config
```

# Rules and Constraints

- **No Host Dependencies:** Do not install dependencies or run build tools directly on the host machine when Docker is configured.
- **Path Invariants:** All Dockerfiles and compose configs must reside in `.docker/`.
- **Standard Names:** Service names must remain `app` and `database`.
