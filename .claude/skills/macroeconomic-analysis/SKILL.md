---
name: macroeconomic-analysis
description: Describe economic conditions from official data. Use when a question concerns inflation, interest rates, growth or jobs.
---

# Macroeconomic analysis

## Purpose
Describe economic conditions from official data.

## When to use
A question concerns inflation, interest rates, growth or jobs.

**Not when:** A forecast is wanted and no model is VALIDATED.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Fetch official series.
2. Check definitions and revisions.
3. Describe.
4. Separate fact from estimate.

## Guidance
- State whether a figure is year-on-year, quarter-on-quarter, seasonally adjusted, nominal or real.
- Later revisions differ from what was known at the time. Say which is used.

## Required tools
Malaysia data module, statsmodels. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Series IDs, dates. If an input is missing, stop and name it.

## Outputs
Sourced summary with observation and release dates.

## Validation
- Figures match the source file.
- Report failures and unknowns beside the successes.

## Restrictions
- No forecast unless from a VALIDATED model.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
