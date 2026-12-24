---
name: fintech-ui-ux
description: Design clear, honest money screens. Use when finance screens are designed or reviewed.
---

# Fintech ui ux

## Purpose
Design clear, honest money screens.

## When to use
Finance screens are designed or reviewed.

**Not when:** The screen is a game scene (use lightweight-2d-game-development).

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. User task.
2. Information order.
3. States.
4. Accessibility.
5. Uncertainty display.

## Guidance
- Mark every screen REAL or VIRTUAL with text and shape, not colour alone.
- Show source, time and live, delayed or historical beside each price.
- Show simulated outcomes as ranges.

## Required tools
Frontend Design plugin, axe, ECharts. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Task, data shape. If an input is missing, stop and name it.

## Outputs
Screen spec or component with tests.

## Validation
- WCAG 2.1 AA checks pass; real and virtual are never confused.
- Report failures and unknowns beside the successes.

## Restrictions
- No urgency tricks. No colour-only gain and loss.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
