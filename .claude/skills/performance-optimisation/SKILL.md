---
name: performance-optimisation
description: Make it faster with proof. Use when something is slow, or a budget is missed.
---

# Performance optimisation

## Purpose
Make it faster with proof.

## When to use
Something is slow, or a budget is missed.

**Not when:** Nothing has been measured yet. Measure first.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Measure.
2. Find the cause.
3. Change one thing.
4. Measure again.

## Guidance
- Use the same machine, data and seed before and after.
- Start Chrome DevTools MCP with `--no-usage-statistics --no-performance-crux --isolated`, then turn it off.

## Required tools
pytest-benchmark, Chrome DevTools MCP. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Budget and scenario. If an input is missing, stop and name it.

## Outputs
Before and after figures.

## Validation
- Results stay identical within tolerance.
- Report failures and unknowns beside the successes.

## Restrictions
- No change without a measurement. Accuracy comes first.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
