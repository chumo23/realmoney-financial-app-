---
name: investment-research
description: Teach how to assess an investment. Use when an asset or idea is studied.
---

# Investment research

## Purpose
Teach how to assess an investment.

## When to use
An asset or idea is studied.

**Not when:** The person asks what to buy or sell. Explain that this app teaches and does not advise.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Business.
2. Accounts.
3. Valuation range.
4. Risks.
5. What would change the view.

## Guidance
- Separate observed facts, model estimates and opinions under their own headings.
- State which single assumption moves the valuation most.

## Required tools
pandas, edgartools (if added). If one is not in the approved install list, ask the owner before adding it.

## Inputs
Virtual company accounts, or public documents the user supplies. If an input is missing, stop and name it.

## Outputs
Research note with ranges and unknowns.

## Validation
- Every figure has a source and date.
- Report failures and unknowns beside the successes.

## Restrictions
- Education only. No personal recommendation and no orders.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
