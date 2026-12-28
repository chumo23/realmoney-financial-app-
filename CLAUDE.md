# CapitalWorld

## Research-driven simulation principle

**CapitalWorld's simulation is an independent artificial economy governed by research-backed real-world economic principles, not a replica or forecasting system of the actual stock market.**

This is the owner's permanent objective (24 December 2026).

- Simulate how markets work, not how a particular market performed. Companies, prices, cycles and failures must emerge from interacting households, firms, banks and investors.
- The core must run without Bursa Malaysia data, paid data or live prices. Do not buy data or contact Bursa.
- Public data may be used only to calibrate and compare. Label untested parameters `uncalibrated`.
- Judge the economy by whether its behaviour makes economic sense, not by whether it matches real prices. Never claim empirical validation without evidence.
- Check established models and open-source implementations before designing a mechanism.
- Build in the order of the roadmap in `docs/simulation/SIMULATION_ARCHITECTURE.md`. Each stage needs the owner's approval.


- Never invent economic formulas, returns, appreciation rates, papers, DOIs or data.
- Before proposing or coding any economic feature, read `docs/research/MODEL_REGISTRY.md` and `docs/research/RESEARCH_POLICY.md`.
- Only models marked `APPROVED` or later in the registry may be implemented. Only the owner approves.
- Label every equation and parameter `PUBLISHED`, `ADAPTED`, `ACCOUNTING`, `GAMEPLAY` or `UNVALIDATED`.
- Published reference values in `CALIBRATION_REPORT.md` are for comparison. Do not use them as engine parameters.
- Real records flow one way into the virtual world. Nothing virtual may write to real records.
- Never overwrite observed market prices with model output.
- The AI assistant explains results. It never produces a market number itself.
- Never discourage necessary real-life spending. See `docs/simulation/ECONOMIC_RULEBOOK.md`.
- Use recorded random seeds, and record failed validation tests as well as passed ones.

The playable game is in `game/` (read `game/README.md`). It must never import `finance` or invent a number: every figure comes from the engine.

Architecture: `docs/simulation/SIMULATION_ARCHITECTURE.md`. Equations: `docs/research/MATHEMATICAL_SPECIFICATIONS.md`. References: `docs/research/references.csv`.

## Toolkit, dependencies and security

**Status: approved by the owner on 24 December 2026.** `docs/toolkit/TEST_REPORT.md` records what is installed and tested.

- Before adding any library, plugin, skill, MCP server or data source, read its registry in `docs/toolkit/`: `SCIENTIFIC_LIBRARIES.md`, `PLUGIN_REGISTRY.md`, `SKILLS_REGISTRY.md`, `MCP_REGISTRY.md`, `DATA_SOURCE_REGISTRY.md`. Full records are in `TOOLKIT_AUDIT.md`.
- Anything without an approved entry needs an audit record and the owner's yes first.
- Follow `docs/toolkit/SECURITY_POLICY.md`. Never read real financial records. Use synthetic data only.
- Never add trading, money-transfer or bank-login ability.
- Compute with the approved numerical libraries. Never estimate a result with a language model.
- Do not store FRED, Yahoo Finance or unlicensed Bursa Malaysia data.
- Python is standard 3.13, not the free-threaded build. Pin versions with hashes, and use releases at least 14 days old.
- Setup steps and tests: `docs/toolkit/INSTALLATION_PLAN.md`.

## Finance app (real money)

- First version approved by the owner on 24 December 2026. Code: `finance/`, `finance_web/`, `tests/finance/`. Start with `finance/README.md`.
- **Never open or read the real records, and never start the app without `--demo` in a development session.** They live in `%LOCALAPPDATA%\CapitalWorld\finance`.
- The simulation must never import `finance`. The one-way link (`finance/game_link.py`, `real_inbox/`, `game/link.py`) is off until the owner turns it on in Settings. Never turn it on for real records. `finance/window.py` joins the two programs into one app.
