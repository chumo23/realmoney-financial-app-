---
name: agent-based-economic-modelling
description: Build agent models when simpler ones fail. Use when an agent model is APPROVED.
---

# Agent based economic modelling

## Purpose
Build agent models when simpler ones fail.

## When to use
An agent model is APPROVED.

**Not when:** A stock-flow model with groups answers the question.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Write the agent rules with sources.
2. Small model.
3. Emergent behaviour tests.
4. Sensitivity.

## Guidance
- Mesa is not in the approved install list. Ask before adding it.
- Keep decision rules few, and source each one.

## Required tools
Mesa (added on approval), SALib. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Rules with evidence labels. If an input is missing, stop and name it.

## Outputs
Model description and test results.

## Validation
- Same seed gives the same run; accounts balance.
- Report failures and unknowns beside the successes.

## Restrictions
- Not the default. A stock-flow core comes first.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
