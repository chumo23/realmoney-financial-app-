---
name: research-paper-verification
description: Prove that a cited paper exists and says what is claimed. Use when any DOI or citation is added or changed.
---

# Research paper verification

## Purpose
Prove that a cited paper exists and says what is claimed.

## When to use
Any DOI or citation is added or changed.

**Not when:** You want new papers (use academic-literature-review).

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Resolve DOI at Crossref.
2. Match title, authors, year at OpenAlex.
3. Check retraction and corrections.
4. Compare the claim with the text.

## Guidance
- Crossref client: `habanero.Crossref().works(ids=doi)`. Second source: `pyalex.Works()["https://doi.org/<doi>"]`, field `is_retracted`.
- Also read the Crossref `update-to` and `relation` fields for corrections.
- A title mismatch means the citation is wrong until proven otherwise. Do not pick the closest match silently.

## Required tools
pyalex, habanero. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Row in references.csv. If an input is missing, stop and name it.

## Outputs
Verified level and date on that row.

## Validation
- Two sources agree on the DOI.
- Report failures and unknowns beside the successes.

## Restrictions
- No level T without reading the text.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
