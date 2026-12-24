---
name: agent-based-economic-modelling
description: Build the virtual economy from interacting agents. Use when work on companies, consumers, investors, banks or markets as agents, once the model is APPROVED.
---

# Agent based economic modelling

## Purpose
Build the virtual economy from interacting agents.

## When to use
Work on companies, consumers, investors, banks or markets as agents, once the model is APPROVED.

**Not when:** The task is a single formula or a ledger entry.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Look for an established model and open-source code first.
2. Write the agent rules with sources.
3. Small model.
4. Balance checks.
5. Emergent behaviour tests.
6. Sensitivity.

## Guidance
- The world is an independent artificial economy, not a copy of Bursa Malaysia or a forecast.
- Mesa is not in the approved install list. Ask before adding it.
- Keep decision rules few, and source each one.

## Required tools
NumPy, SALib, Mesa (needs approval). If one is not in the approved install list, ask the owner before adding it.

## Inputs
Rules with evidence labels. If an input is missing, stop and name it.

## Outputs
Model description and test results.

## Validation
- Same seed gives the same run; accounts balance.
- Report failures and unknowns beside the successes.

## Restrictions
- Every flow goes through the stock-flow accounts. Prices come from agents trading, never from a copied real price series.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
