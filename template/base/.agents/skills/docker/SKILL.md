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
   - `dev.sh` must execute `docker compose -f .docker/compose.yaml up`.
   - `exec.sh` must execute commands inside the `app` container: `docker compose -f .docker/compose.yaml exec app <command>`.

5. **Validate Setup:**
   - Run `docker compose -f .docker/compose.yaml config` to validate compose syntax.

# Canonical Commands

```bash
# Start container environment
bash dev.sh

# Rebuild containers
bash dev.sh --build

# Run command inside application container
bash exec.sh <command>

# Validate compose configuration
docker compose -f .docker/compose.yaml config
```

# Rules and Constraints

- **No Host Dependencies:** Do not install dependencies or run build tools directly on the host machine when Docker is configured.
- **Path Invariants:** All Dockerfiles and compose configs must reside in `.docker/`.
- **Standard Names:** Service names must remain `app` and `database`.
