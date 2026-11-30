---
trigger: model_decision
description: Database rules for ordering text shown to people, integrity, closed types, immutable history, and type-bound columns. Apply when a SQL database is part of the project.
---

# Database Rules

Control instructions are in English; project documentation and user dialogue stay in Brazilian Portuguese (`pt-BR`).

## 1. Ordering text shown to people

Every list of names (customers, employees, addresses, products) ordered **in the database** and shown to a person must use a locale-aware collation, not the database default. For Brazilian Portuguese on PostgreSQL, use the ICU collation:

```sql
ORDER BY nome COLLATE "pt-BR-x-icu"
```

In SQLAlchemy: `Cliente.nome.collate("pt-BR-x-icu")`.

**Why:** the database default (for example, `en_US.utf8` on Alpine images, which use musl) may order by character code, which places accented words after `z` and uppercase before lowercase. Changing the locale name does not help when the C library does not implement language ordering, so use the explicit `COLLATE` in the query.

**Verify before relying on it:** run the ordering query with a few accented names in the project's own database image, with and without `COLLATE`. Record the decision if the project chooses a different approach.

**Do not apply** to technical orderings (identifiers, dates, stable tie-breaks): they are not shown as a list of names.

## 2. Integrity and traceability

Prefer native database mechanisms (constraints, triggers, partial indexes) over ad-hoc application workarounds: the database is the last line of defense for data integrity. Every new or modified table follows the three patterns below.

### 2.1 Type is a closed list, never free text

Columns that classify a record (`tipo`, `estado`, `status`, `finalidade`, `origem`, `modo`, `categoria`, `classificacao`, `politica`) MUST NOT accept arbitrary free text.

| Who defines the values | How to model it |
| --- | --- |
| Application code branches on it (a new value requires new code) | Enum in application code **and** enum/check constraint in the database |
| Business/admin users register values without code changes | Dedicated lookup table with foreign key |

- In application code, always reference the enum symbol, never a bare string literal (`TipoEvento.CRIADO`, not `"CRIADO"`).
- **Exception:** external third-party standard values (MIME types, external provider error codes) may remain bounded text columns (`VARCHAR(255)`).
- **Value naming:** use full words, never abbreviations or cryptic codes (`PESSOA_FISICA`, not `PF`; `EM_MANUTENCAO`, not `MAINT`), using the exact same text in code and database.

### 2.2 Mutable state whose history matters gets an append-only history table

Ask for every mutable column: **will anyone need to know who changed it, when, and why?** If yes:

- keep the current-value column for fast reads;
- store changes in a dedicated history table that refuses `UPDATE` and `DELETE`;
- when feasible, record the history via a **database trigger** in the same transaction so no code path can skip it.

**Exception:** live transient state whose past is not audited (such as a live position ping) may be overwritten directly, with the exception documented.

### 2.3 Columns that apply only to a subset of rows are bound to the type

- One or two conditional columns: allow `NULL`, and enforce via a `CHECK` constraint (or trigger if cross-table) that the value is required for the matching type and forbidden for others. Never invent `0` or placeholder strings for "not applicable".
- A larger group of conditional columns: normalize into a child table, one row per matching record.

### 2.4 Mandatory schema review checklist

Before committing any schema or model change, verify:

- [ ] No type/status column uses unconstrained free text, and code never compares or writes bare string literals for enums.
- [ ] Every mutable column is classified: either has an immutable history trail or is a documented exception.
- [ ] Every type-conditional column is enforced by `CHECK`, trigger, or child table.
