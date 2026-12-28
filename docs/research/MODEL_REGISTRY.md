# Model registry

> CapitalWorld's simulation is an independent artificial economy governed by research-backed real-world economic principles, not a replica or forecasting system of the actual stock market.

Statuses are defined in `RESEARCH_POLICY.md`. The new roles and the architecture were **approved on 24 December 2026. Stages 1 and 2 were approved and are built. Stage 3 was approved on 25 December 2026 and is built. Stages 4 and 5 were approved on 26 December 2026 and are built. Stage 6 was approved on 28 December 2026 and is built**. Models of later stages stay PROPOSED until their stage is approved. Nothing is calibrated or empirically validated.

## The eight existing models under the new objective
Six stay as they are or grow in importance. Two change role. None is discarded.

| ID | Model | Suitable? | New role |
|---|---|---|---|
| FIN-01 | GJR-GARCH market index | Not as the source of prices, because it generates prices without buyers or sellers | **Benchmark.** Emergent share prices are compared with it |
| FIN-02 | Factor model of shares | Not as the source of share returns, for the same reason | **Measuring tool.** Estimates each share's market sensitivity from emergent prices |
| FIN-03 | Trading costs | Yes | Same, with a virtual fee schedule. The spread comes from the dealer |
| PRT-01 | Performance measurement | Yes | Same |
| PRT-02 | Long-term ranges | Yes | Same, using virtual history. Can be checked against many runs of the economy itself |
| PRT-03 | VaR and CVaR | Yes | Same |
| PRT-04 | Allocation | Yes | Same, as a comparison tool |
| PRT-05 | Discounted cash flow | Yes, **more important** | How investors judge what a virtual company is worth |
| Ledger | One-way sync and double entry | Yes, **more important** | Grows to cover every agent |

FIN-01 and FIN-02 stay `APPROVED` for the prototype until this change of role is approved.

## Proposed models for the virtual economy

| ID | Mechanism | Proposed rule | Rival | Stage | Status |
|---|---|---|---|---|---|
| ECO-01 | Goods prices and output | Stock-driven price and hiring rule [LENGNICK13] | [ASSENZA15] rule failed in stages 1 and 2; logit shoppers [GUALDI15]; markup rule [DOSI10] | 1 | BUILT, changed from the approved choice |
| ECO-02 | Jobs and wages | Search, posted wages, falling wage demands when unemployed [LENGNICK13] | Productivity-linked wage [DOSI10] | 1 | BUILT |
| ECO-03 | Household spending | Stage 1: rises with cash held [LENGNICK13]. Stage 2: share of income plus share of savings [CAIANI16], published values | [ASSENZA15] rule failed without banks, works with them; buffer stock [CARROLL97] | 1 | BUILT, changed from the approved choice |
| ECO-04 | Shared accounts | Stock-flow consistent ledger [CAIANI16, NIKZEZ17] | None acceptable | 1 | BUILT |
| ECO-05 | Machines and investment | Capacity-driven investment [ASSENZA15] | Profit and capacity [CAIANI16] | 2 | BUILT, gate missed by one mark |
| ECO-06 | Credit | Rate rises with debt, lending limited by bank capital [ASSENZA15] | Debt-to-sales limit [DOSI10] | 2 | BUILT, gate missed by one mark |
| ECO-07 | Failure and entry | Negative net worth or unpaid bills mean exit; lenders bear losses [ASSENZA15, CAIANI16] | Threshold rule [GUALDI15] | 2 | BUILT, gate missed by one mark |
| ECO-08 | Interest rate | Smoothed Taylor rule [TAYLOR93, MCNELIS23] | Fixed rate | 2 | BUILT, gate missed by one mark |
| ECO-09 | Taxes and benefits | Simple tax and unemployment benefit [CAIANI16, DOSI10] | No government | 2 | BUILT, gate missed by one mark |
| MKT-01 | Share prices | Switching investors and a dealer [FRANKE12, WESTER12] | Order book [CHIARELLA09]; FIN-01 | 3 | BUILT, gate met |
| MKT-03 | Company value | Profit that fades towards the average, with forecasts learned from reports [OHLSON95, ASHTON11] | PRT-05; last year's profit alone | 3 | BUILT, gate met |
| MKT-04 | Dealer and share accounts | One dealer with limited cash and shares [GABKOI21, COMFOR10] | Market clearing [BROHOM98] | 3 | BUILT, gate met |
| MKT-05 | Spending from share prices | 3.2 cents a year per unit of the lasting gap between price and value, building up slowly [CHORNEN21, LETLUD04, CAROTS11] | All share wealth, which counted profits twice; no link | 3 | BUILT, gate met |
| MKT-02 | Borrowing by investors | Loan limits and forced sales [THURNER12] | None | Not built in stage 5: share cash is still kept apart from the banks | CANDIDATE |
| HOU-05 | Buying and selling homes | Bids and offers [BAPTISTA16, CARRO22] | HOU-01 price equation | 4 | Built, uncalibrated |
| HOU-06 | Mortgages and home savings | Loan limits [CARRO22], exact accounts, repossession | Separate housing wealth effect | 4 | Built, uncalibrated |
| HOU-07 | Renting | Rent bids and leases [BAPTISTA16, CARRO22] | Fixed rent yield | 4 | Built, uncalibrated |
| ECO-10 | Innovation and growth | Research, imitation and competition [DOSI10] | Solow trend | 5 | BUILT, stage 5 gate missed on long-run stability |
| ECO-11 | Bank contagion | Several banks. Losses pass between them [GAIKAP10], [DOSI15] | One bank | 5 | BUILT, stage 5 gate missed on long-run stability |
| PLY-01 | The player's account and one-way link | Outside account, exact ledger, real bills never change results | Excused payments, failed in practice | 6 | BUILT |
| PLY-02 | Shares, homes and a business for the player | Same markets and rules as everyone; control premium [DYCZIN04] | Starting a new company | 6 | BUILT |
| PLY-03 | Score | Time-weighted return on holdings [GIPS20] | Net worth, which reflects real income | 6 | BUILT |
| PLY-04 | Scenarios | One cause changes, effects follow | Setting results directly, forbidden by the rulebook | 6 | BUILT, sizes hypothetical, "faster ideas" UNVALIDATED |
| PLY-05 | Customers compare the price of a shop you run | CES demand [HOTTMAN16], for that shop only | Every shop compared, which unsettled the economy | 7 | BUILT |

**Mechanisms still without a chosen rule:** supply chains between firms, imports and exchange rates, population and careers, insurance, and property vacancy.

## Earlier candidates and what happens to them
| ID | Now |
|---|---|
| MAC-01 | Replaced by the ECO models. A VAR becomes a comparison tool |
| MAC-02 | Becomes ECO-08 |
| MAC-03 Phillips curve | Dropped as an equation, because inflation must emerge. It becomes a pattern to test for |
| MAC-04 Exchange rate | Parked. The first economy is closed |
| MAC-05, MAC-06 | Become ECO-10 and ECO-05 |
| BUS-01 to BUS-05 | Replaced by ECO-01, 02, 05 and 07. Logit demand and the Altman warning score stay as options |
| HOU-01, HOU-02 | Benchmarks for HOU-05. HOU-03, the mortgage formula, is kept |
| PFN-01 to PFN-03 | Alternatives for ECO-03, careers, and player feedback only |

## Price and volatility models compared

| Model | Heavy tails | Clustering | Reacts more to falls | Crashes | Estimation | Decision |
|---|---|---|---|---|---|---|
| Geometric Brownian Motion | No | No | No | No | Trivial | BENCHMARK |
| GARCH(1,1), normal | Partly | Yes | No | Weak | Easy | BENCHMARK |
| **GJR-GARCH, Student-t** | Yes | Yes | Yes | Through tails and volatility | Easy | APPROVED, proposed to become BENCHMARK |
| Heston | Yes | Yes | Yes | Partly | Hard, volatility is hidden | REJECTED for now, no option pricing needed |
| Merton jump-diffusion | Yes | No | No | Yes, as single jumps | Moderate, rare events | REJECTED, conflicts with intraday crash evidence and double-counts |
| Two-regime switching | Partly | Yes, through regimes | No | Partly | Moderate | BENCHMARK |
| Regime-switching GARCH | Yes | Yes | Possible | Yes | Hard | CANDIDATE if FIN-01 fails on crashes |
| Agent-based (Franke and Westerhoff) | Yes | Yes, longest memory | Not by design | Emerges | Hard, simulation-based | **PROPOSED as MKT-01**, the source of prices |

The table combines source findings with properties that follow from the equations. Properties of our fitted versions will be tested, not assumed.

## Version history
| Date | Change |
|---|---|
| 2026-12-24 | v0.1, first proposals |
| 2026-12-24 | v0.2, references matched, valuation source added, risk test tightened. No model choice changed |
| 2026-12-24 | v0.3, eight models approved, prototype 0.1.0 built and tested on simulated data |
| 2026-12-24 | PRT-02 v0.2, uncertainty about the average return added after test V9 showed ranges that were too narrow |
| 2026-12-24 | v1.0 proposal, objective changed to an independent virtual economy. FIN-01 and FIN-02 change role, 14 new models proposed |
| 2026-12-24 | v1.1, architecture approved; ECO-01 to ECO-04 built. BUILT means coded and tested, not calibrated or validated. ECO-01 and ECO-03 now use the Lengnick rules |
| 2026-12-24 | v1.2, ECO-05 to ECO-09 built and tested. Stage 2 gate not met |
| 2026-12-24 | v1.3, stage 2 repaired: shops differ, failed shops close, normal-cost pricing, published spending values and machine life, slower taxes |
| 2026-12-26 | Stage 5 built, ECO-10 and ECO-11. Two versions put through the final tests; the gate is missed on long-run stability. A stage 4 lease fault was corrected |
| 2026-12-28 | ECO-05 gets an expansion rule for sold-out small shops. Endless slumps no longer occur. Gate still missed on T14 |
| 2026-12-28 | Stage 6 built, PLY-01 to PLY-04. MKT-03 changed from stage 6 on: investors learn from company records |
| 2026-12-28 | PLY-01 and PLY-02 changed after the first final run: player money returns to circulation, at most 1% of homes per player. 13 of 14 marks met, gate for stage 7 met |
| 2026-12-28 | PLY-05 added: customers compare the price of a shop the player runs. 4 of 5 marks met, long stability with a player missed by one world |
