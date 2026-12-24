---
name: financial-statement-analysis
description: Read company or player-business accounts. Use when statements are supplied.
---

# Financial statement analysis

## Purpose
Read company or player-business accounts.

## When to use
Statements are supplied.

**Not when:** The question is about price or allocation.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Check the three statements tie.
2. Ratios.
3. Trends.
4. Cash quality.
5. Explain.

## Guidance
- Check: assets = liabilities + equity; closing cash matches the cash flow statement; profit flows into retained earnings.
- Show the formula and the line items behind each ratio.

## Required tools
pandas, pdfplumber. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Statements. If an input is missing, stop and name it.

## Outputs
Ratios with formulas and page references.

## Validation
- Balance sheet balances; cash ties to the balance sheet.
- Report failures and unknowns beside the successes.

## Restrictions
- No buy or sell advice.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
