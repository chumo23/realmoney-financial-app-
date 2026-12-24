---
name: real-estate-simulation
description: Design property features on evidence. Use when a property feature is designed or changed (HOU-01 to HOU-04).
---

# Real estate simulation

## Purpose
Design property features on evidence.

## When to use
A property feature is designed or changed (HOU-01 to HOU-04).

**Not when:** The model behind the feature is not APPROVED.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Check registry.
2. Value.
3. Rent.
4. Vacancy.
5. Loan.
6. Costs.
7. Sale.

## Guidance
- NAPIC data are all rights reserved. Do not publish or bundle them without permission.
- Date every tax, fee and lending rule, because they change.

## Required tools
pandas, NumPy. If one is not in the approved install list, ask the owner before adding it.

## Inputs
NAPIC and BNM data. If an input is missing, stop and name it.

## Outputs
Specification and tests.

## Validation
- Loan schedule ends at zero; dated Malaysian taxes and fees.
- Report failures and unknowns beside the successes.

## Restrictions
- No assumed appreciation. Vacancy stays UNVALIDATED until sourced.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
