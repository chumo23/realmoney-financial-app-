---
name: business-simulation
description: Design player businesses on evidence. Use when a player business feature is designed or changed (BUS-01 to BUS-05).
---

# Business simulation

## Purpose
Design player businesses on evidence.

## When to use
A player business feature is designed or changed (BUS-01 to BUS-05).

**Not when:** The model behind the feature is not APPROVED.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Check registry.
2. Demand.
3. Cost.
4. Price.
5. Stock and queues.
6. Cash.
7. Failure.

## Guidance
- Profit is not cash. Model payment delays before failure rules.
- The Altman score is a warning label only and never triggers failure.

## Required tools
NumPy; SimPy on approval. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Approved models, sector data. If an input is missing, stop and name it.

## Outputs
Specification and tests.

## Validation
- Profit ties to cash and balance sheet.
- Report failures and unknowns beside the successes.

## Restrictions
- No invented margins or growth rates.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
