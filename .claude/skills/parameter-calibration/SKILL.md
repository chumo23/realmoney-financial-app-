---
name: parameter-calibration
description: Set parameters from public data, or label them as hypothetical. Use when a model is APPROVED and needs parameter values.
---

# Parameter calibration

## Purpose
Set parameters from public data, or label them as hypothetical.

## When to use
A model is APPROVED and needs parameter values.

**Not when:** The model is not yet APPROVED in MODEL_REGISTRY.md. Stop and say so.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Fix the sample and test split first.
2. Estimate.
3. Standard errors.
4. Diagnostics.
5. Sensitivity.
6. Record.

## Guidance
- With no suitable public data, use a documented hypothetical value and mark the mechanism as uncalibrated. Do not buy data.
- `arch` works best with returns in percent. Record the scaling beside every parameter.
- GJR-GARCH is stationary when alpha + gamma/2 + beta is below 1, for symmetric shocks. Check it.
- First recover known parameters from simulated data. If that fails, do not fit real data.

## Required tools
statsmodels, arch, SciPy, SALib. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Approved model, dataset with checksum. If an input is missing, stop and name it.

## Outputs
CALIBRATION_REPORT.md entry with ranges.

## Validation
- Repeatable from a seed; recovers known parameters from made-up data.
- Report failures and unknowns beside the successes.

## Restrictions
- Never copy published values in as engine parameters.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
