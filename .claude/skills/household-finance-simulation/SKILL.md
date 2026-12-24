---
name: household-finance-simulation
description: Model income, spending, debt and saving. Use when a household feature is designed or changed (PFN-01 to PFN-03).
---

# Household finance simulation

## Purpose
Model income, spending, debt and saving.

## When to use
A household feature is designed or changed (PFN-01 to PFN-03).

**Not when:** The task is about real records (use financial-ledger-engineering).

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Check registry.
2. Income.
3. Essentials.
4. Debt.
5. Saving.
6. Shocks.

## Guidance
- Food, medicine, shelter, utilities and education are never penalised.
- Income-group results must not be shown as judgements about people.

## Required tools
NumPy, statsmodels. If one is not in the approved install list, ask the owner before adding it.

## Inputs
DOSM survey data, approved models. If an input is missing, stop and name it.

## Outputs
Specification and tests.

## Validation
- Budget identity holds every month.
- Report failures and unknowns beside the successes.

## Restrictions
- Never discourage necessary real spending.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
