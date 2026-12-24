# Model registry

**The eight stock and portfolio models and the architecture were approved by chumo on 24 December 2026** for a research prototype on simulated data. Nothing is calibrated or validated. Statuses are defined in `RESEARCH_POLICY.md`. Full specifications are in `MATHEMATICAL_SPECIFICATIONS.md`.

## Stocks and portfolios: approved for the prototype

| ID | Purpose | Model | Main rivals | Why this one | Status |
|---|---|---|---|---|---|
| FIN-01 | Market index returns and volatility | GJR-GARCH(1,1) with Student-t shocks and a constant premium | GBM, GARCH, Heston, regime switching, agent-based | Captures heavy tails, clustering and larger reactions to falls; fits Malaysian studies; estimable from closing prices | APPROVED |
| FIN-02 | Individual shares and correlations | Factor model with the FIN-01 market factor, no hidden excess return | DCC, copulas, independent shares | Correlations rise with market volatility without a separate contagion mechanism | APPROVED |
| FIN-03 | Cost of trading | Dated fee schedule plus spread; optional impact term | Flat percentage, no cost | Fees are facts, not estimates | APPROVED (impact term UNVALIDATED, not built) |
| PRT-01 | Performance measurement | Time-weighted return, volatility, Sharpe ratio, maximum drawdown | Money-weighted return | Removes the effect of real deposits and spending | APPROVED |
| PRT-02 | Long-term wealth ranges | Stationary block bootstrap, with FIN-01 as cross-check | Normal Monte Carlo | Uses observed returns with few assumptions | APPROVED |
| PRT-03 | Loss risk | CVaR beside VaR | VaR alone | Shows how bad the bad cases are | APPROVED |
| PRT-04 | Allocation lessons | Equal weight as the standard; shrunk mean-variance as comparison | Plain mean-variance | Evidence does not support presenting optimised weights as better | APPROVED |
| PRT-05 | Share valuation | Discounted cash flow with ranges | Multiples, single-point DCF | Transparent; output is a range | APPROVED |

## Price and volatility models compared

| Model | Heavy tails | Clustering | Reacts more to falls | Crashes | Estimation | Decision |
|---|---|---|---|---|---|---|
| Geometric Brownian Motion | No | No | No | No | Trivial | BENCHMARK |
| GARCH(1,1), normal | Partly | Yes | No | Weak | Easy | BENCHMARK |
| **GJR-GARCH, Student-t** | Yes | Yes | Yes | Through tails and volatility | Easy | **APPROVED** |
| Heston | Yes | Yes | Yes | Partly | Hard, volatility is hidden | REJECTED for now, no option pricing needed |
| Merton jump-diffusion | Yes | No | No | Yes, as single jumps | Moderate, rare events | REJECTED, conflicts with intraday crash evidence and double-counts |
| Two-regime switching | Partly | Yes, through regimes | No | Partly | Moderate | BENCHMARK |
| Regime-switching GARCH | Yes | Yes | Possible | Yes | Hard | CANDIDATE if FIN-01 fails on crashes |
| Agent-based (Franke and Westerhoff) | Yes | Yes | Not by design | Emerges | Hard, simulation-based | CANDIDATE for a separate "how bubbles form" lesson |

The table combines source findings with properties that follow from the equations. Properties of our fitted versions will be tested, not assumed.

## Other areas: shortlist only, each needs a full review

| ID | Mechanism | Leading candidate | Benchmark | Status |
|---|---|---|---|---|
| MAC-01 | Integrated economy | Stock-flow consistent core with household and firm groups | VAR; full agent-based | CANDIDATE |
| MAC-02 | Policy rate | Smoothed Taylor rule, Malaysian estimates | Constant rate | CANDIDATE |
| MAC-03 | Inflation | Expectations-augmented Phillips curve with import prices | Four-quarter average | CANDIDATE, evidence conflicts |
| MAC-04 | Exchange rate | Random walk | Interest parity | CANDIDATE |
| MAC-05 | Growth | Solow trend for potential output | Fixed trend | CANDIDATE |
| MAC-06 | Business investment | Profit rate and capacity use | Accelerator | CANDIDATE, contested in the literature |
| BUS-01 | Demand | Logit demand with price sensitivity | Constant elasticity | CANDIDATE |
| BUS-02 | Production | Cobb–Douglas | Fixed proportions | CANDIDATE |
| BUS-03 | Pricing | Differentiated Bertrand | Markup on cost; Cournot | CANDIDATE |
| BUS-04 | Inventory and queues | Newsvendor; multi-server queue | Fixed stock rule | CANDIDATE |
| BUS-05 | Failure | Running out of cash; Altman score shown as a warning only | None | CANDIDATE |
| HOU-01 | House prices | Momentum plus correction to fundamentals | Random walk with drift | CANDIDATE, no Malaysian parameters |
| HOU-02 | Fundamental value | User cost of housing | Rent multiple | CANDIDATE |
| HOU-03 | Mortgage | Standard reducing-balance formula | None needed | CANDIDATE |
| HOU-04 | Vacancy | None selected | None | UNVALIDATED |
| PFN-01 | Household spending | Income-group spending rates, buffer-stock later | Fixed saving rate | CANDIDATE |
| PFN-02 | Income and skills | Mincer earnings equation | Flat growth | CANDIDATE |
| PFN-03 | Player bias feedback | Prospect theory, feedback only | Expected utility | CANDIDATE |

## Version history
| Date | Change |
|---|---|
| 2026-12-24 | v0.1, first proposals |
| 2026-12-24 | v0.2, references matched, valuation source added, risk test tightened. No model choice changed |
| 2026-12-24 | v0.3, eight models approved, prototype 0.1.0 built and tested on simulated data |
| 2026-12-24 | PRT-02 v0.2, uncertainty about the average return added after test V9 showed ranges that were too narrow |
