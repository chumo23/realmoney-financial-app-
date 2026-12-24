---
name: financial-data-security
description: Protect personal financial data. Use when storage, logs, export, secrets or dependencies change.
---

# Financial data security

## Purpose
Protect personal financial data.

## When to use
Storage, logs, export, secrets or dependencies change.

**Not when:** The work touches public datasets only.

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. List the data touched.
2. Threats.
3. Least access.
4. Encrypt.
5. Redact logs.
6. Test.
7. Review.

## Guidance
- Read docs/toolkit/SECURITY_POLICY.md first.
- Never print a secret or a real amount, even in an error message.
- Claude Code sends what it reads to Anthropic. Real data must stay outside the project folder.

## Required tools
keyring, SQLCipher, Bandit, pip-audit. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Design or diff. If an input is missing, stop and name it.

## Outputs
Findings and required fixes.

## Validation
- Secret scan clean; logs hold no amounts or names.
- Report failures and unknowns beside the successes.

## Restrictions
- Synthetic data only. Never open the real database.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
