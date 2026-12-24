---
name: financial-risk-management
description: Measure loss risk. Use when risk figures are needed (PRT-01, PRT-03).
---

# Financial risk management

## Purpose
Measure loss risk.

## When to use
Risk figures are needed (PRT-01, PRT-03).

**Not when:** Only a return figure is needed.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Choose horizon.
2. VaR and CVaR.
3. Drawdown.
4. Stress cases.
5. Explain.

## Guidance
- Say the confidence level, horizon and sign convention every time.
- Scaling by the square root of time fails when volatility clusters. Simulate the horizon instead.

## Required tools
NumPy, arch. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Returns or simulated paths. If an input is missing, stop and name it.

## Outputs
Risk table with method and limits.

## Validation
- VaR breach test on held-out data.
- Report failures and unknowns beside the successes.

## Restrictions
- CVaR always shown beside VaR.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
