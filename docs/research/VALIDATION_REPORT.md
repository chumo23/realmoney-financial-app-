# Validation report

**No model is validated.** The tests that need no real prices have been run on simulated data. Tests and pass marks are fixed here before results are seen. Pass marks are our design choices and are open to your changes before testing starts.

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

**V9b, fixed on 24 December 2026 before its final test:** the corrected PRT-02 passes if its 90% range holds 86% to 94% of outcomes in every setting, using 2,400 simulated worlds that were not used while developing the fix. Settings: 15 or 30 years of history, 6 or 24 month blocks, 10 or 30 years ahead. Development runs on other worlds, with 30 years of history, had already shown 87% to 89%, so this mark confirms the fix and is not a blind prediction. The 15-year settings had not been tried.

**Change on 24 December 2026, before any test was run:** V10 now needs at least 1,000 days. These tests have low power on short samples [LOPEZ33]. By our calculation, 250 days would catch a 5% threshold that is really breached 7% of the time only 30% of the time. With 1,000 days this rises to 75%.

## Results
### Prototype 0.1.0 on simulated data, 24 December 2026
All parameters are made-up test values. Full numbers: `research_prototype/results.json`. Unit tests: 19 of 19 passed.

| Test | Result | Verdict |
|---|---|---|
| V1 recover known parameters, 200 runs of 5,000 days | True value inside the 95% interval in 92.5% (α), 90.0% (γ), 95.5% (β), 92.5% (ν) | Pass. γ sits exactly on the lower limit |
| V9 long-term ranges, 400 simulated worlds, 30 years of history | 90% range held 84.5%, 80.8% and 78.0% of outcomes with 6, 24 and 60 month blocks | **6 and 24 months pass, 60 months fails.** All are narrower than claimed |
| V10 breach tests, 400 series of 2,000 days | Correct model rejected 7.5% of the time on the joint test; constant volatility rejected 70.5% | The test works. It has not judged a real market |
| V11 optimised against equal weight, 200 worlds | Optimised was better in 1% | Reported only. The simulated world has no assets that are truly better after risk, which favours equal weight |
| V12 extreme starts | Fine at 2 and 5 times normal volatility. Stopped by the safety limit at 10 times | **Partial.** Historical crisis starts need real data |
| V13 sensitivity, one at a time | Median worst 10-year fall between 31% and 46% across six settings | Joint ranges still to do |
| V14 accounting | Balanced after each of 20,000 random ledger actions | Pass for the ledger prototype |
| V15 reproducibility | Two runs identical on one machine | Second machine still to do |

Compared with GBM, FIN-01 produced heavy tails (daily excess kurtosis 3.98 against −0.01) and clustering (0.17 against 0.00 at one day). This shows it can produce these features, not that it matches Malaysia. **V2 to V8 need real prices and have not been run.**

### Prototype 0.2.0: long-term ranges corrected, 24 December 2026
**Cause.** The first version treated the historical average return as if it were the true one. Thirty years of returns only pin that average down loosely.

**Test V9b.** 2,400 simulated worlds that were not used while developing the fix. Share of outcomes inside the 90% range:

| History | Block | 10 years ahead | 30 years ahead | Old method, 10 and 30 years |
|---|---|---|---|---|
| 15 years | 6 months | 88.4% | 88.7% | 76.4%, 61.6% |
| 15 years | 24 months | 92.0% | **94.2%** | 70.6%, 55.5% |
| 30 years | 6 months | 88.4% | 87.7% | 83.0%, 71.8% |
| 30 years | 24 months | 88.0% | 88.5% | 80.4%, 68.3% |

**Verdict: seven of eight settings pass. One fails**, because 94.2% is just above the 94% limit set beforehand, so the range is slightly too wide. The method was not adjusted afterwards. We will use 6 month blocks as the default and avoid 24 month blocks with under 30 years of history.

**What this does not show.** In these worlds the true average return never changes. Real markets may not be so stable, and the real-data part of V9 is still to run. Unit tests: 20 of 20 passed. All other results are unchanged from 0.1.0.

### Equation checks
Equation checks on simulated numbers only, 24 December 2026:

| Check | Result |
|---|---|
| Student-t scaling gives variance 1 (FIN-01) | 0.9997 |
| Long-run variance equals its target of 1 (FIN-01) | 1.0000 |
| Correlation formula against simulation (FIN-02) | 0.608 against 0.606 |
| CVaR against the exact normal answer (PRT-03) | 2.065 against 2.063 |
| Best shrinkage against the formula (PRT-04) | 0.80 against 0.80 |
| Mean block length of 24 (PRT-02) | 24.01 |

These show that the equations were copied and combined correctly. They say nothing about realism.
