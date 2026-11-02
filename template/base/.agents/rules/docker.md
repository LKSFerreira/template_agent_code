---
trigger: model_decision
description: Rules for using Docker Compose in projects generated from this template.
---

# Docker Rules

- Use `.docker/compose.yaml` as the default Compose file.
- Use `bash dev.sh` to start the environment when that script exists. Customize it through `.dev.env` (see the variables documented in the script header), not by editing the script.
- Use `bash dev.sh exec <comando>` to run commands in the `app` service.
- Do not install dependencies on the host when the project has a configured Docker environment.
- Keep standard service names such as `app` and `database` unless the stack requires more specific names.
- Do not version `.env`; keep `.env.example` as the safe reference.
- Store Docker templates in `.agents/templates/.docker/`.
