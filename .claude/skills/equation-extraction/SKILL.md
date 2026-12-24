---
name: equation-extraction
description: Copy an equation from a paper without errors. Use when an equation enters MATHEMATICAL_SPECIFICATIONS.md.
---

# Equation extraction

## Purpose
Copy an equation from a paper without errors.

## When to use
An equation enters MATHEMATICAL_SPECIFICATIONS.md.

**Not when:** The equation is an accounting identity you can derive (label it ACCOUNTING).

## Before starting
Read `CLAUDE.md` and `docs/research/RESEARCH_POLICY.md`. For anything economic, find its ID in `docs/research/MODEL_REGISTRY.md`. For a new dependency or data source, check `docs/toolkit/`.

## Workflow
1. Prefer arXiv LaTeX source.
2. Transcribe.
3. Define symbols and units.
4. Rebuild in SymPy.
5. Test limiting cases.
6. Compare with the PDF by eye.

## Guidance
- arXiv offers LaTeX source for most papers. For a PDF, record page and equation number.
- Watch for: variance or standard deviation, simple or log returns, annual or per-period rates, sign conventions, and percent-scaled data.
- In SymPy, declare assumptions such as `positive=True`, then test limits and units.

## Required tools
SymPy, pdfplumber. If one is not in the approved install list, ask the owner before adding it.

## Inputs
Paper, page and equation number. If an input is missing, stop and name it.

## Outputs
Specification with source location and SymPy check.

## Validation
- Units agree; one published number reproduced where the paper gives one.
- Report failures and unknowns beside the successes.

## Restrictions
- Unclear symbols are marked UNVALIDATED, never guessed.
- Use synthetic financial data only. Never open real records.
- Compute with the approved libraries. Never supply a number from the language model.
- Label equations and parameters with the evidence labels in the research policy.
