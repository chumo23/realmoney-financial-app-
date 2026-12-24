---
name: historical-backtesting
description: Replay a strategy on past data honestly. Use when a strategy or rule is tested on history.
---

# Historical backtesting

## Purpose
Replay a strategy on past data honestly.

## When to use
A strategy or rule is tested on history.

**Not when:** No licensed or user-owned price data are available. Say so, and offer a synthetic scenario.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Check licence and known-from dates.
2. Apply dated costs.
3. Walk forward.
4. Compare with equal weight and buy-and-hold.

## Guidance
- Decide at the close of day t, trade no earlier than day t+1.
- Count every variant tried. The best of many looks good by chance.
- Use the fee schedule that applied on each date.

## Required tools
pandas, DuckDB. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Licensed data, rules, fee schedule. If an input is missing, stop and name it.

## Outputs
Report with costs, drawdown and number of trials.

## Validation
- A strategy that peeks at the future must be caught by a test.
- Report failures and unknowns beside the successes.

## Restrictions
- No unlicensed prices. State survivorship and look-ahead limits.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
