---
name: financial-ledger-engineering
description: Build correct double-entry ledgers. Use when ledger schema or posting rules change.
---

# Financial ledger engineering

## Purpose
Build correct double-entry ledgers.

## When to use
Ledger schema or posting rules change.

**Not when:** The amounts are simulation estimates that never post to a ledger.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Define accounts.
2. Balanced postings.
3. Append-only.
4. Reversal, never edit.
5. Migrate.
6. Reconcile.

## Guidance
- Every transaction: at least two postings that sum to zero, in one database transaction.
- Store currency with each amount. Never sum across currencies.
- Correct by posting a reversal. Block UPDATE and DELETE with triggers.

## Required tools
SQLAlchemy, Alembic, Hypothesis. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Chart of accounts, events. If an input is missing, stop and name it.

## Outputs
Schema, migration and property tests.

## Validation
- Debits equal credits for generated cases; amounts are whole sen.
- Report failures and unknowns beside the successes.

## Restrictions
- No floating-point money. No deletes.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
