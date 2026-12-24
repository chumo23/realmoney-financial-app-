---
name: monte-carlo-simulation
description: Run repeatable random simulations. Use when a range or probability of outcomes is needed.
---

# Monte carlo simulation

## Purpose
Run repeatable random simulations.

## When to use
A range or probability of outcomes is needed.

**Not when:** A closed-form answer exists. Use it, and keep simulation as a check.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Set seed and path count.
2. Run.
3. Check convergence.
4. Report ranges.

## Guidance
- Use `numpy.random.default_rng(seed)`. For parallel work use `SeedSequence.spawn`.
- Report the standard error of every estimated percentile or mean.

## Required tools
NumPy, SciPy. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Parameter set, seed, horizon. If an input is missing, stop and name it.

## Outputs
Percentile bands with simulation error.

## Validation
- Doubling the paths changes results by less than the stated tolerance.
- Report failures and unknowns beside the successes.

## Restrictions
- Show ranges, not one number. Never call the result a forecast.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
