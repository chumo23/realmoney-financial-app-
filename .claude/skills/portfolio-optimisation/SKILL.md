---
name: portfolio-optimisation
description: Show how allocation methods behave. Use when allocation lessons or comparisons (PRT-04).
---

# Portfolio optimisation

## Purpose
Show how allocation methods behave.

## When to use
Allocation lessons or comparisons (PRT-04).

**Not when:** The person wants advice for their own money. Teach the method and stop there.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Equal weight first.
2. Shrunk covariance.
3. Solve in CVXPY.
4. Out-of-sample comparison.

## Guidance
- Use `sklearn.covariance.LedoitWolf` for the covariance matrix.
- State constraints in CVXPY one by one, and check `problem.status` is `optimal` before reading weights.

## Required tools
CVXPY, scikit-learn. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Virtual return data, constraints. If an input is missing, stop and name it.

## Outputs
Weights, constraints and comparison with equal weight.

## Validation
- Weights sum to 1; matches a hand-solved small case.
- Report failures and unknowns beside the successes.

## Restrictions
- Never present optimised weights as better without evidence.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
