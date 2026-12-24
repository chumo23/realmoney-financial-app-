---
name: mathematical-model-selection
description: Choose between rival models fairly. Use when a mechanism needs a model.
---

# Mathematical model selection

## Purpose
Choose between rival models fairly.

## When to use
A mechanism needs a model.

**Not when:** The model is already APPROVED and only needs parameters (use parameter-calibration).

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. List needs.
2. Compare two or more models and a naive benchmark.
3. Score evidence, data need, cost and limits.
4. Recommend.

## Guidance
- Compare on held-out error, information criteria, and whether the needed Malaysian data exist.
- Prefer the simpler model unless the richer one wins out of sample.

## Required tools
statsmodels, arch, scikit-learn. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Literature review, data availability. If an input is missing, stop and name it.

## Outputs
MODEL_REGISTRY.md entry marked PROPOSED.

## Validation
- A naive benchmark is always included.
- Report failures and unknowns beside the successes.

## Restrictions
- Only the owner marks a model APPROVED.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
