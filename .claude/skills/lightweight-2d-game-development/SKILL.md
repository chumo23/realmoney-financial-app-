---
name: lightweight-2d-game-development
description: Build the Phaser game layer. Use when scenes, sprites, input or maps change.
---

# Lightweight 2d game development

## Purpose
Build the Phaser game layer.

## When to use
Scenes, sprites, input or maps change.

**Not when:** The change is economic logic. That belongs in the engine.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Keep economics out of the scene.
2. Load.
3. Update.
4. Draw.
5. Test.
6. Profile.

## Guidance
- Phaser 4 differs from Phaser 3. Check current docs through Context7 before using an API.
- Use texture atlases and object pools. Destroy listeners when a scene shuts down.

## Required tools
Phaser, Tiled, Vitest, Playwright. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Scene brief, engine state. If an input is missing, stop and name it.

## Outputs
Scene code and tests.

## Validation
- Scene can be rebuilt from engine state alone.
- Report failures and unknowns beside the successes.

## Restrictions
- No economic formula in game code.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
