---
name: stock-flow-consistency
description: Keep every ringgit accounted for. Use when any economy or ledger rule changes.
---

# Stock flow consistency

## Purpose
Keep every ringgit accounted for.

## When to use
Any economy or ledger rule changes.

**Not when:** The change touches display only.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Write balance sheet and flow matrix.
2. Code.
3. Check rows and columns.
4. Long run without shocks.

## Guidance
- Use whole sen (integers) for ledger amounts.
- Test with Hypothesis on random flows, plus a 100-year run without shocks.

## Required tools
NumPy, Hypothesis. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Sectors, instruments, flows. If an input is missing, stop and name it.

## Outputs
Matrices and passing identity tests.

## Validation
- Every row and column sums to zero in whole sen.
- Report failures and unknowns beside the successes.

## Restrictions
- A step that fails is cancelled, never adjusted to fit.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
