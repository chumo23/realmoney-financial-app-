---
name: scientific-validation
description: Test whether the virtual economy behaves in economically meaningful ways. Use when a model or a change to it is to be released.
---

# Scientific validation

## Purpose
Test whether the virtual economy behaves in economically meaningful ways.

## When to use
A model or a change to it is to be released.

**Not when:** Criteria have not been written yet. Write and date them first.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Write pass criteria.
2. Run many seeds and extreme cases.
3. Compare emergent behaviour with published findings.
4. Publish passes and failures.

## Guidance
- Do not require a match with any real security. Matching a real price is not a pass criterion.
- Cover: accounting, supply and demand, price formation, competition, profitability, feedback loops, liquidity, credit, volatility, cycles, bankruptcy, contagion, long-run stability and extreme conditions.
- Say "empirically validated" only when the evidence is there. Otherwise say what was tested.
- Test the features the model claims: tails, clustering, autocorrelation, VaR breaches.
- Allow for multiple testing when many checks are run.

## Required tools
SciPy, statsmodels, pytest. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Model, seeds, published findings; public data where useful. If an input is missing, stop and name it.

## Outputs
VALIDATION_REPORT.md entry.

## Validation
- Criteria are dated before the results.
- Report failures and unknowns beside the successes.

## Restrictions
- No criterion changes after seeing results without a dated note.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
