---
name: historical-backtesting
description: Test a strategy honestly on virtual market history. Use when a strategy or rule is tested on past virtual prices, or on optional public data.
---

# Historical backtesting

## Purpose
Test a strategy honestly on virtual market history.

## When to use
A strategy or rule is tested on past virtual prices, or on optional public data.

**Not when:** The aim is to predict or copy a real share price. That is outside this project.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Generate or load the history.
2. Apply the fees in force.
3. Walk forward.
4. Repeat over many seeds.
5. Compare with equal weight and buy-and-hold.

## Guidance
- Decide at the close of day t, trade no earlier than day t+1.
- Count every variant tried. The best of many looks good by chance.
- Use the fee schedule that applied on each date.

## Required tools
pandas, DuckDB. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Virtual price history with seeds, rules, fee schedule. If an input is missing, stop and name it.

## Outputs
Report with costs, drawdown and number of trials.

## Validation
- A strategy that peeks at the future must be caught by a test.
- Report failures and unknowns beside the successes.

## Restrictions
- Never needs real prices. A result in the virtual market says nothing about real returns.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
