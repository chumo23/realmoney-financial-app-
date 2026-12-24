---
name: scientific-validation
description: Test a model against criteria set beforehand. Use when a calibrated model is to be released.
---

# Scientific validation

## Purpose
Test a model against criteria set beforehand.

## When to use
A calibrated model is to be released.

**Not when:** Criteria have not been written yet. Write and date them first.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Write pass criteria.
2. Run out of sample.
3. Compare with benchmark.
4. Publish passes and failures.

## Guidance
- Test the features the model claims: tails, clustering, autocorrelation, VaR breaches.
- Allow for multiple testing when many checks are run.

## Required tools
SciPy, statsmodels, pytest. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Calibrated model, held-out data. If an input is missing, stop and name it.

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
