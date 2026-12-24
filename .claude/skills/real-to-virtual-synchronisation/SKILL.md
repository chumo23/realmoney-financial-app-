---
name: real-to-virtual-synchronisation
description: Keep the one-way rule intact. Use when code or design touches the path from real records to the virtual world.
---

# Real to virtual synchronisation

## Purpose
Keep the one-way rule intact.

## When to use
Code or design touches the path from real records to the virtual world.

**Not when:** Both sides of the change are inside the virtual world.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Read the event contract.
2. Turn a real event into a signed, minimal copy.
3. Append to inbox.
4. Apply once.
5. Test isolation.

## Guidance
- Event fields: random ID, entry version, kind (such as income, expense or refund), date, amount in sen, the ID of the expense a refund belongs to, and contract version. Nothing else, and no spending category.
- The finance app writes to the inbox. The simulation opens it read-only and stores applied IDs in its own database.
- Required tests: real ledger cannot be opened, replay is harmless, real file checksum is unchanged.

## Required tools
SQLite, Pydantic, pytest. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Event contract version. If an input is missing, stop and name it.

## Outputs
Contract, code and isolation tests.

## Validation
- Virtual process cannot open the real database; replaying an event changes nothing.
- Report failures and unknowns beside the successes.

## Restrictions
- No return path of any kind. No real descriptions, names or account numbers cross.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
