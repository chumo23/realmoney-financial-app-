---
name: local-first-architecture
description: Keep the app working offline and private. Use when a new service, dependency or network call is proposed.
---

# Local first architecture

## Purpose
Keep the app working offline and private.

## When to use
A new service, dependency or network call is proposed.

**Not when:** The change adds no service, storage or network call.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Ask if local works.
2. Define the offline case.
3. List hosts.
4. Backup and restore.

## Guidance
- New network hosts must be named one by one. No wildcards.
- A backup counts only after a restore has been tested.

## Required tools
SQLite, FastAPI. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Proposal. If an input is missing, stop and name it.

## Outputs
Decision note and host list change.

## Validation
- App passes tests with the network off.
- Report failures and unknowns beside the successes.

## Restrictions
- No account, telemetry or cloud store without approval.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
