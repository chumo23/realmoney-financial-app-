# Simulation architecture

**v0.2, approved 24 December 2026.** Only the market, portfolio and ledger parts have a prototype.

## Recommendation
Use a **stock-flow consistent core with groups of households and firms**, and attach the market model to it. Do not begin with a full agent-based economy.

| Option | For | Against | Decision |
|---|---|---|---|
| Separate formulas | Fast to build | Nothing adds up; double counting | Rejected |
| Stock-flow core with groups | Every ringgit is traceable; small enough to test and explain | Behaviour rules are contested; less detail | **Recommended** |
| Full agent-based | Rich behaviour; one published model competes with standard forecasts [POLEDNA23] | No Malaysian version found; needs detailed input-output data; the open-source version is AGPL-3.0 | Later, as a comparison |
| DSGE or VAR | Standard in policy work; a Malaysian DSGE exists [MCNELIS23] | DSGE has little room for players and firms; VAR is not a structural world | VAR as benchmark |

## Two separate worlds
```mermaid
flowchart LR
  A[Real records] -->|one-way copy events| B[Sync inbox]
  B --> C[Virtual ledger]
  E[Simulation engine] --> C
  C --> E
  E --> G[Results and explanations]
  D[Market data store] -->|Real and Replay modes| E
```
The virtual side has read-only access to a stream of events and no credentials for the real ledger. The restriction is enforced outside the application's own rules: separate files, a separate process, a key the simulation never receives and a read-only inbox. Details are in `docs/toolkit/SECURITY_POLICY.md`.

## Layers
1. **Data store.** Observed prices and statistics with observation date and known-from date. Read-only for the engine.
2. **Economy core.** Quarterly. Households, firms, banks, government, central bank, rest of the world.
3. **Market layer.** Daily. FIN-01 to FIN-03.
4. **Player layer.** Portfolio, businesses, property, debt. PRT-01 to PRT-05.
5. **Ledger.** Double entry for every event.
6. **Explanation layer.** The AI assistant reads results and cannot write to any layer above.

## How the economy connects
| Link | Direction and delay | Evidence | Confidence |
|---|---|---|---|
| Inflation and growth → policy rate | Gradual, heavy smoothing | [MCNELIS23] Malaysia | Medium |
| Policy rate → loan rates | Delay to be estimated | BNM data available | To do |
| Rates → demand | US output peaks after about 6 quarters | [CEE05] | Medium for direction, low for Malaysian size |
| Demand → jobs and income | To be reviewed | None read | Low |
| Income → spending | Differs by income group | [MURUG13] Malaysia | Medium |
| Demand → inflation | Small and uncertain | [IMF18147] and [WILLIAMS26] conflict | Low |
| Demand → company revenue | Accounting | Identity | High |
| Company profits → share cash flows | Accounting | Identity | High |
| Economy → share returns | See below | [WELGOY08] warns against predictability | Low |

## Preventing double counting
1. **One owner per variable.** Each variable is written by one model only.
2. **No separate demand curve.** Demand is the sum of spending in the core. Adding a reduced-form interest-rate curve would count the same effect twice.
3. **One source of crashes.** FIN-01 produces them. No jump process is added.
4. **News only once.** If the economy moves shares, it does so through the surprise part of the economic result. The market shock variance is reduced by the same amount, so total volatility stays as calibrated.
5. **Expected changes do not move prices.** Otherwise players could trade on published forecasts, which the evidence does not support.
6. **Delays break loops.** Each step uses last period's values where the evidence shows a delay.

## Order of one step
Record real-world events → apply data or scenario → daily market moves and trades → month end: income, spending, loans → quarter end: production, wages, prices, policy rate → balance checks → save state. If a balance check fails, the step is cancelled and reported.

## Accounting checks on every step
- Every payment has a payer and a receiver.
- Every financial asset is someone's liability, so net financial assets sum to zero.
- Closing balance = opening balance + flows + revaluation.

## Feedback stability
Before use, the economy core is linearised and its largest root must be below 1. It is also run for 100 years without shocks to confirm stable ratios. A limit placed on a variable to stop it exploding counts as a failure to investigate, not a fix.

## Market modes
| Mode | Prices from | Player effect on prices | Label shown |
|---|---|---|---|
| Real Market | Observed data only | None | Source, time, live, delayed or historical |
| Historical Replay | Observed data known at that date | None | "Historical. Hidden: what happened next" |
| Synthetic Scenario | FIN-01 and FIN-02 | None in the first build | "Simulated. Not a forecast" |

The three modes use separate storage areas, so a simulated price cannot appear as an observed one.

## Reproducibility
State = (engine version, parameter set, data checksum, scenario, seed, event log). Any result can be rebuilt from these.

## Technology and cost
- **Research code:** Python with NumPy, SciPy, pandas, statsmodels and arch. All free and open source; licences to be recorded in the toolkit audit.
- **App engine:** decided after the app's codebase is known. The Python version supplies reference outputs that the app version must match.
- **Computing needs, measured on one core:** 10,000 ten-year daily market paths in 1.1 seconds; 30 shares over 1,000 one-year paths in 0.13 seconds. No GPU or cloud cluster is needed for the first build. The economy core has not been measured.
- **Money:** software RM0. Official Malaysian statistics RM0. **Bursa price data is the one likely cost**, and no quote has been obtained.
