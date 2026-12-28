# Simulation architecture

**v1.0, approved by chumo on 24 December 2026, with the go-ahead for stage 1. Stage 2 was approved later the same day, stage 3 on 25 December 2026 and stages 4 and 5 on 26 December 2026.** Stage 6 was approved on 28 December 2026. Stage 7 needs its own approval. Replaces v0.2, which was approved the same day for a narrower goal.

## Objective
> CapitalWorld's simulation is an independent artificial economy governed by research-backed real-world economic principles, not a replica or forecasting system of the actual stock market.

Its companies, households, investors, banks, homes and prices are its own. It needs no Bursa Malaysia data, paid data or live prices.

## Design in one paragraph
Individual households, firms, banks and investors follow simple published rules and meet in markets. Prices, jobs, profits, failures and cycles come out of those meetings. One double-entry ledger covers everyone, so every payment has a payer and a receiver. This joins agent-based modelling with stock-flow consistent accounting, as Caiani and co-authors do [CAIANI16].

```mermaid
flowchart TB
  H[Households] -- work --> F[Firms]
  F -- wages --> H
  H -- spending --> F
  F -- orders --> K[Machine makers]
  B[Banks] -- loans --> F
  B -- mortgages --> H
  H -- deposits --> B
  F -- accounts and dividends --> S[Share market]
  I[Investors] <-- trades --> S
  H <-- buy, sell, rent --> P[Property market]
  C[Central bank] -- interest rate --> B
  G[Government] -- taxes and benefits --> H
  Y[You] <--> S
  Y <--> P
  Y -- own and run --> F
  O[Outside account: copies of real income and expenses] --> Y
```

## Who is in it (starting sizes)
| Agent | Number | Basis |
|---|---|---|
| Households | 1,000 to 3,000 | 1,000 in [LENGNICK13], 3,000 in [ASSENZA15] |
| Consumer-goods firms | 100 to 200 | Same |
| Machine makers | 20 to 50 | 50 in [ASSENZA15] |
| Banks | 1 until month 240, then 8 | One in [ASSENZA15]; several are needed for contagion |
| Investor groups | Fundamental and trend followers | [FRANKE12] |
| Share dealer, government, central bank | 1 each | Needed for the accounts to close |

## How each result emerges
| You asked for | Mechanism | Main source | State |
|---|---|---|---|
| Product prices from supply, demand and competition | A firm that sells out below the average price raises its price. One with unsold goods above the average price cuts it. Shoppers compare a few sellers | [ASSENZA15]. A laboratory study [PQLAB15] is still to be read | New |
| Revenue from demand, price and sales | Sum of actual sales | Accounting | New |
| Production from labour, capital and technology | Output limited by workers and machines; productivity grows through research spending | [ASSENZA15, DOSI10] | New |
| Profit | Sales less wages, interest and wear | Accounting | New |
| Company value | Expected cash flows discounted for risk | PRT-05 | **Exists** |
| Share prices from investors and fundamentals | Investors switch between valuing the firm and following the trend. A dealer moves the price with net orders | [FRANKE12, WESTER12] | New, tested alone |
| Property prices | Buyers bid from income, loan limits and expected growth. Sellers cut prices of unsold homes | [BAPTISTA16] | New |
| Interest rates and inflation | Central bank rule. Inflation is measured from firms' own prices, not produced by a formula | [TAYLOR93], MAC-02 | New |
| Credit | Loan rate rises with borrower debt. Bank capital limits lending | [ASSENZA15] | New |
| Success and failure | A firm with negative net worth fails. Lenders take the loss and a new firm enters | [ASSENZA15, RICCETTI12] | New |
| Contagion | A bank fails when losses exceed its capital and passes losses to its lenders | [GAIKAP10] | New |
| Business cycles | Not programmed. They should arise from the links above | [ASSENZA15, LENGNICK13] | To test |

### Core equations, `PUBLISHED` forms
```
Firm price     sold out and price < average:      P' = P·(1 + η)
               unsold goods and price > average:  P' = P·(1 − η),  η random in (0, 0.1)
Firm output    Y* = Y ± ρ·(gap between demand and supply)
Production     Y = utilisation · κ · K
Leverage       λ = (debt + gap) / (equity + debt + gap)
Spending       C = smoothed income + χ·deposits
Investors      fundamental: d = φ·(value − price) + noise;  trend: d = χ·(last price change) + noise
Share price    p' = p + μ·(net orders)
Bank fails if  assets after losses < liabilities
```
Parameter values in the papers are starting points, not facts about any country. Every value will be labelled **uncalibrated** until tested. Full specifications come first in each stage.

## Connecting shares to the real side of the virtual economy
- Investors' value estimate comes from each firm's own accounts through MKT-03, with quarterly reports on different days.
- Household spending responds weakly to share prices. Profits reach households as dividends, so only the gap between price and company value adds spending, and only the part owners treat as lasting. Adding share wealth on top of dividends counted profits twice.
- Investors and the dealer trade with an opening endowment kept apart from the real side, so with the spending link off the real side is identical to stage 2.
- The dealer is a real participant with a balance sheet. Without one, money would appear when prices move by formula.
- Investors cannot spend cash they do not have.

Westerhoff [WESTER12] finds that linking shares and the economy tends to destabilise both. These links therefore start switched off and are raised gradually.

## Time
| Step | What happens |
|---|---|
| Virtual day | Share trading |
| Virtual month | Hiring, production, shopping, wages, loans, homes, profits, failures |
| Virtual quarter | Company reports, central bank decision |

## Your money
Real income and expenses arrive through an **outside account**, shown as its own line in the accounts. This stops them being confused with money made in the economy. RM3,000 equals the average monthly pay in the economy when you join. Money enters the economy only when you buy something, so a player who buys nothing changes nothing. Bills above your cash are owed without interest and never force a sale. Nothing travels back.

## Accounting rules
- Every payment has a payer and a receiver, and every loan is someone's asset.
- Closing balance = opening balance + flows + revaluation.
- If any check fails, the step is cancelled and reported.
- Each variable has one owner. No formula may add an effect that agents already produce.

## What the research warns about
| Risk | Evidence | Response |
|---|---|---|
| Sudden collapse from a small parameter change | Unemployment jumps from near 0 to 1 at a threshold [GUALDI15]; 2 of 100 long runs hit an extended crisis [RICCETTI12] | Map safe regions before choosing values |
| Realistic charts for the wrong reasons | Matching facts does not prove the mechanism [FAGIOLO19] | Switch each mechanism off and confirm that its effect disappears |
| Results driven by update order | A synchronous-updating artefact drove one published result [AXTFAR25] | Randomise order and repeat |
| Too volatile | Unemployment in [CAIANI16], investment in [ASSENZA15] | Report and do not tune silently |
| Too many choices | Behaviour rules can be arbitrary [BAPTISTA16] | One published rule per decision, with one rival |

## Open-source models considered
| Project | Fit | Licence and state | Decision |
|---|---|---|---|
| BAM Engine (Python) | Households, firms and banks. No share or property market | MIT, beta, one maintainer | Useful independent cross-check. **Needs a toolkit audit first** |
| BeforeIT.jl (Julia) | Detailed national economy | Its documentation says AGPL-3.0 and its repository holds an Apache-2.0 file. Unresolved | Reference only |
| Mesa 3.5.5 (Python) | General agent framework, no economics | Apache-2.0, not installed | Not needed. Arrays are simpler for these rules |
| Eurace@Unibi | Broad economy with a share index | Licence not confirmed | Reference only |
| Bank of England style housing models | Close match for property | MIT licence | Rules and published settings used in stage 4, no code copied |

**Recommendation:** write a compact engine with the approved numerical packages, following published rules, and check it against published results. No new package is required.

## Roadmap
Each stage starts with full specifications and ends with a test report for your approval.

| Stage | Build | Must show before moving on |
|---|---|---|
| 1 (built, gate met 24 Dec 2026) | Households, firms, jobs, goods, shared ledger | Books balance. Prices respond to shortages. Stable for 100 virtual years. Safe parameter region mapped |
| 2 (built and repaired 24 Dec 2026, gate missed by one mark) | Banks, loans, machines, failures, government, central bank | Cycles without scripted shocks. More failures in downturns. Investment swings more than output |
| 3 (built 25 Dec 2026, gate met) | Share market built on company accounts | Prices follow company value loosely. Heavy tails and lasting turbulence. No free money |
| 4 (built and repaired 26 Dec 2026, gate met) | Homes, rent and mortgages | Prices respond to supply, lending and rates. Cycles fade when price expectations are switched off |
| 5 (built 26 Dec 2026, endless slumps repaired 28 Dec. Gate missed: 89 of 100 long worlds stable, 95 needed) | Several banks, contagion, innovation | Rare but wide failures. Long-run growth |
| 6 (built 28 Dec 2026. 13 of 14 marks and the gate met; long stability 86 of 100, 95 wanted) | You: portfolio, property, running a business, one-way sync, scenarios | Your real spending never affects your score. Your choices matter, without a guaranteed winning strategy |

| 7 (built 28 Dec 2026, screens and own pace approved by chumo) | The playable game in `game/`: a local service and the approved screens. Made-up pay and bills. It can read practice records from the finance app; real records are not connected | Every action balances and is saved, tests never change the game, copies never show the player's future |

## Modes
| Mode | State |
|---|---|
| Virtual economy, with scenarios | **The core** |
| Real Market and Historical Replay | Parked. They may return as optional extras and must never feed the core |

## Cost and computing
Software and research RM0. Data RM0. No licence. Stage 1 runs 100 virtual years in about 15 seconds on one processor core, stage 2 in about 13 seconds.
