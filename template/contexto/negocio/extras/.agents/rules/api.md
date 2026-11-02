---
trigger: model_decision
description: Path versioning and contract evolution rules for HTTP APIs. Apply whenever the project exposes or changes HTTP endpoints.
---

# HTTP API Rules

Control instructions are in English; project documentation and user dialogue stay in Brazilian Portuguese (`pt-BR`).

## 1. Path versioning: mandatory on every endpoint

- Every HTTP endpoint lives under `/api/v<N>/`. Today: `/api/v1/`.
- This applies to **all** endpoints, including provider webhooks, signature/confirmation pages, and the OpenAPI documentation, even if they will never have another version.
- Only exception: `/favicon.ico`, a browser convention that is not an API endpoint.
- In code, the prefix comes from a single constant (for example, `PREFIXO_API_V1` in the module that owns versioning). Do not write `/api/v1` literally in routers or generated links. Tests use the literal path, because they verify the public contract.
- A contract test guarantees that no route escapes the prefix.

**Why:** uniformity and predictability of the public contract, decided by the project owner. For the system, the version in a webhook path is irrelevant: the message contract belongs to the provider. Do not reopen this decision on technical arguments; if it must change, record the new decision as an ADR that replaces this rule.

## 2. What changes inside a version

Compatible (stays in `v1`):

- a new route;
- a new **optional** input field;
- a new response field;
- a new documented error value.

Contract break (requires `v2`):

- removing or renaming a route or field;
- changing the type, format, or meaning of a field;
- making an input field required;
- changing the success HTTP status or an authorization rule in a way that makes a current consumer fail.

## 3. Introducing a new version

1. Create the `v2` router reusing the same domain services. Business rules are never duplicated; only the HTTP layer changes.
2. Keep `v1` and `v2` in parallel until consumers migrate.
3. Signal the `v1` deprecation with the `Deprecation` and `Sunset` headers and record the date in `.metadocs/`.
4. Remove `v1` only after the agreed date.

## 4. Third-party integrations

The version that matters in an integration is the one of the **contract owner**. The consumed version is pinned in configuration (for example, `PROVIDER_API_VERSION`), and the external format is translated in the integration adapter. A provider change is solved in the adapter, not in the webhook path.
