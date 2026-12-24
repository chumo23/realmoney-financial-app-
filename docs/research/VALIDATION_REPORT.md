# Validation report

**No validation has been run. No model is validated.** Tests and pass marks are fixed here before results are seen. Pass marks are our design choices and are open to your changes before testing starts.

| ID | Test | Applies to | Pass mark |
|---|---|---|---|
| V1 | Recover known parameters from simulated data | FIN-01 | True value inside the 95% interval in 90% to 99% of 200 runs |
| V2 | Heavy tails, at daily and monthly horizons | FIN-01 | Historical kurtosis and tail index inside the simulated 95% range |
| V3 | Volatility clustering at lags 1 to 100 | FIN-01 | At least 90% of historical values inside the simulated 95% band |
| V4 | No simple predictability | FIN-01 | Return autocorrelation not significant at 5%, adjusted for number of lags |
| V5 | Worst fall and time to recover | FIN-01 | Historical worst fall between the 5th and 95th simulated percentiles |
| V6 | Out-of-sample volatility forecast | FIN-01 | Not significantly worse than GARCH(1,1), and better than constant volatility |
| V7 | Correlation in falling and rising markets | FIN-02 | Historical gap inside the simulated 95% range. Failure is likely enough that DCC is held in reserve |
| V8 | Spread of long-term outcomes across shares | FIN-02 | Share of companies trailing cash is in the range seen in data |
| V9 | Coverage of long-term ranges | PRT-02 | 90% range contains 80% to 97% of rolling historical outcomes. Overlapping periods make this a weak test, and the report must say so |
| V10 | Loss threshold breaches | PRT-03 | Breach frequency and independence tests not rejected at 5%, on at least 1,000 days |
| V11 | Optimised against equal weight | PRT-04 | No pass mark. The result is reported whichever way it falls |
| V12 | Extreme starts: 1997 to 1998, 2008, 2020 | All | No numerical failure, no broken limit, results labelled hypothetical |
| V13 | Parameter sensitivity | All | One-at-a-time and joint ranges reported |
| V14 | Accounting | All | Every ledger balances exactly to the sen on every step |
| V15 | Reproducibility | All | Same seed and version gives identical output on two machines |

Benchmarks for V2 to V6 are GBM, GARCH(1,1) and two-regime switching. If a benchmark does as well as the proposed model, the simpler model is used.

**Change on 24 December 2026, before any test was run:** V10 now needs at least 1,000 days. These tests have low power on short samples [LOPEZ33]. By our calculation, 250 days would catch a 5% threshold that is really breached 7% of the time only 30% of the time. With 1,000 days this rises to 75%.

## Results
No model has been validated. Equation checks on simulated numbers only, 24 December 2026:

| Check | Result |
|---|---|
| Student-t scaling gives variance 1 (FIN-01) | 0.9997 |
| Long-run variance equals its target of 1 (FIN-01) | 1.0000 |
| Correlation formula against simulation (FIN-02) | 0.608 against 0.606 |
| CVaR against the exact normal answer (PRT-03) | 2.065 against 2.063 |
| Best shrinkage against the formula (PRT-04) | 0.80 against 0.80 |
| Mean block length of 24 (PRT-02) | 24.01 |

These show that the equations were copied and combined correctly. They say nothing about realism.
