---
trigger: model_decision
description: Database rules for ordering text shown to people. Apply when a SQL database is part of the project.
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

## 2. Indexes

An index used to order by a collation must be created with that same collation, or the database will not use it.
