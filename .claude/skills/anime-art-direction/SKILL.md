---
name: anime-art-direction
description: Keep an original, consistent 2D anime look. Use when characters, city or interface art is made.
---

# Anime art direction

## Purpose
Keep an original, consistent 2D anime look.

## When to use
Characters, city or interface art is made.

**Not when:** The task is a finance screen.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Style sheet.
2. Palette.
3. Proportions.
4. Sample.
5. Review.
6. Export.

## Guidance
- Record author, date, tool and licence for each asset in `assets/ASSETS.md`.
- Fix one pixel scale, one light direction and one palette before making many assets.

## Required tools
Krita (optional), Tiled. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Scene brief. If an input is missing, stop and name it.

## Outputs
Style guide and asset record with licence.

## Validation
- Every asset has an author and licence.
- Report failures and unknowns beside the successes.

## Restrictions
- No copying of existing characters or a living artist’s style.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
