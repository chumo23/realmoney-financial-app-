# Validation report

**No model is validated.** The tests that need no real prices have been run on simulated data. Under the revised objective, tests V2 to V8 on Bursa prices are parked, and behaviour tests E1 to E14 take their place. Tests and pass marks are fixed here before results are seen. Pass marks are our design choices and are open to your changes before testing starts.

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

## Behaviour tests for the virtual economy (proposed)
These replace matching real prices as the main test. Every test uses at least 100 seeds, reports the spread, and is fixed in detail before its stage is run. Passing means the behaviour makes economic sense. It is **not** empirical validation.

| ID | Your criterion | What must be seen | Compared with | Stage |
|---|---|---|---|---|
| E1 | Accounting consistency | Every balance exact on every step | Identity | All |
| E2 | Supply and demand | A supply cut raises price and lowers quantity; a demand rise raises both | Theory | 1 |
| E3 | Price formation | Prices settle in a band, and the spread between sellers narrows with more shopping around | LENGNICK13, GUALDI15 | 1 |
| E4 | Market competition | More sellers mean lower markups. Firm sizes are skewed | DOSI10, AXTELL01 | 1, 5 |
| E5 | Business profitability | Efficient firms earn more and grow. Profits are not guaranteed | DOSI10 | 1, 2 |
| E6 | Feedback loops | Switching off a link removes its effect and nothing else | FAGIOLO19 | All |
| E7 | Liquidity | Prices move more when dealers or lenders have less capital | THURNER12 | 3 |
| E8 | Credit and debt | More debt means a higher rate and more failures | ASSENZA15 | 2 |
| E9 | Volatility | Heavy tails, and turbulence that lasts beyond 100 days | FRANKE12, CONT01 | 3 |
| E10 | Economic cycles | Investment swings more than output, consumption less | DOSI10, STOWAT99 | 2 |
| E11 | Bankruptcy | Failures rise in downturns and do not all happen at once in normal times | ASSENZA15, GUALDI15 | 2 |
| E12 | Contagion | Usually contained, occasionally widespread | GAIKAP10 | 5 |
| E13 | Long-term stability | 100 virtual years without collapse or explosion in at least 95% of seeds, inside the chosen parameter region | GUALDI15 | All |
| E14 | Extreme conditions | No impossible values. Any safety stop is reported | None | All |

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

### Study: turbulence and extreme starts, 24 December 2026
We ran the published Franke and Westerhoff trader model with its US parameters, and compared it with FIN-01 at its made-up test values. 300 markets of 5,000 days each.

| Measure | Trader model | FIN-01 |
|---|---|---|
| Daily volatility | 0.98% | 1.00% |
| Link between move sizes after 1 day | 0.15 | 0.17 |
| After 20 days | 0.12 | 0.10 |
| **After 100 days** | **0.050** | 0.009 |
| Excess kurtosis | 1.8 | 4.1 |
| Tail index, lower means heavier | 3.8 | 3.4 |

- **Turbulence memory:** much better in the trader model. This is the main weakness of FIN-01.
- **Heavy tails:** weaker in the trader model. Borrowing by investors is the candidate fix [THURNER12].
- **Extreme starts:** starting with prices far from value, up to 5 log units, gave no impossible prices, because the model works in log prices. Correction was very slow, though: after 1,000 days a gap of 5 was still 1.5. This is a different stress from FIN-01's ten-times volatility test, so the two are not directly comparable.
- **Long-term ranges:** the 0.2.0 correction still applies. In the virtual economy it can be checked against many runs, where the true spread is known.

The comparison depends on FIN-01's test values, which were not fitted to the same data. Script: `research_prototype/study_trader_market.py`.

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

## Stage 1 test plan, fixed 24 December 2026 before these tests were run
One 20-year trial run (seed 1) was looked at first, to check that the code ran. "Months" exclude the warm-up. A world is one random seed.

**Replication of Lengnick (2013), published rules and values, 10 worlds of 1,200 months after a 600-month warm-up**

| ID | Published result | Pass mark |
|---|---|---|
| R1 | Unemployment between 0% and 4.3% | At least 95% of months inside |
| R2 | Unmet demand below 0.03% in 95% of periods | The same |
| R3 | Median 9% of firms change price in a month | 6% to 12% |
| R4 | Firm-size skewness about 1.88 | Median 1.0 to 2.8 |
| R5 | Phillips and Beveridge curves slope down | Negative link in at least 9 of 10 worlds, for each |
| R6 | Without falling wage demands, unemployment exceeds 50% | The same, average of the last 10 of 100 years |
| R7 | More money raises only prices in the very long run | Money +50%: after 50 years prices +45% to +55%, output within 1% |

**Behaviour tests.** Four rule combinations are screened: price rule (Lengnick or Assenza) by spending rule (Lengnick or Assenza). A combination must pass E1 and E13 to be chosen. Among those that do, the one passing most of E2 to E6 wins, and a tie goes to the fully published Lengnick set.

| ID | Set-up | Pass mark |
|---|---|---|
| E1 | Exact checks of every account and all goods, every month of every run | No error |
| E2a | Output per worker cut 10% for good, against the same world without it | Months 13 to 36: price up and quantity down, 95% interval clear of zero |
| E2b | Household money +5% | Output up over years 1 to 4 and price up over years 5 to 10, both clear of zero |
| E3 | Chance of comparing prices 5%, 25%, 50% | Price spread falls at each step. Monthly average price stays within 20% of its median in 95% of months |
| E4 | 50, 100, 200 firms for the same households | Average markup falls at each step. Firm-size skewness above zero in 90% of worlds |
| E5 | One firm in ten is 10% more productive | Those firms have more staff and more profit per firm in 90% of worlds |
| E6 | Switch off price comparison, wage changes, or switching jobs | Spread rises; wages stay fixed; job moves by employed people stop. Accounts stay exact |
| E13 | 100 worlds of 100 years after a 20-year warm-up | At least 95 worlds with no month above 20% unemployment and last-decade prices within 25% of the first decade |
| E14 | Money x10 and ÷10, output per worker halved, 90% out of work, no stock, one seller each | No impossible value for 10 years. Outcomes reported |

## Stage 1 results, 24 December 2026
Code: `research_prototype/run_stage1.py`. Numbers: `results_stage1.json`. **The economy behaves sensibly on the planned tests, but it is only a partial copy of the published model. It is uncalibrated and not empirically validated.**

| ID | Result | Verdict |
|---|---|---|
| R1 | 99.9% of months inside 0% to 4.3%. Average 1.0%, highest 4.9% | Pass |
| R2 | Unmet demand below 0.03% in 61% of months | **Fail** |
| R3 | 4% of firms reprice in a month | **Fail** |
| R4 | Firm-size skewness 0.68 | **Fail** |
| R5 | Both curves slope down in 10 of 10 worlds. The Phillips link is weak (−0.21), the Beveridge link strong (−0.79) | Pass |
| R6 | Unemployment 29% without falling wage demands | **Fail**, though in the published direction |
| R7 | Money +50%: prices +47.5%, output +0.05% | Pass |
| E1 | No accounting error in any run | Pass |
| E2a | Output per worker −10%: prices +4.3% (3.4 to 5.3), quantity −10.3% (−10.4 to −10.2) | Pass |
| E2b | Money +5%: output +0.9% (0.8 to 1.0) in years 1 to 4, prices +2.8% (2.4 to 3.2) in years 5 to 10 | Pass |
| E3 | Price spread 1.9%, 1.3%, 1.2% as comparing rises. All months inside the band | Pass |
| E4 | Markup 2.01, 1.22, 1.15 for 50, 100, 200 firms. Sizes right-skewed in all worlds | Pass |
| E5 | 10% more productive firms: 1.8 times the staff and 2.6 times the profit, in all worlds | Pass |
| E6 | Each switch removed its effect. Accounts stayed exact | Pass |
| E13 | 100 of 100 worlds stable | Pass |
| E14 | No impossible value. **Two cases collapsed:** money cut to a tenth (75% unemployment after 10 years) and one shop per household (99%) | Pass, with collapses reported |

**Choice of rules.** Using the price rule, the spending rule or both from ASSENZA15 gave average unemployment of 49%, 56% and 79% in 4 trial worlds each. None was stable, so the Lengnick rules were kept, as the plan required.

**How unclear text was settled.** An early version made pay cuts by cash-short firms permanent. It gave the wrong slope for the Beveridge curve. Several readings were compared on trial seeds 20 to 23, and the temporary pay cut was adopted because it gave both published curves. R1 to R7 were then run on other seeds. Because the reading was chosen with the published results in view, R1 and R5 are weaker evidence than they look. Another reading would have passed R2 but lost the Phillips curve.

**Safe settings.** Fourteen settings were moved one at a time to a low and a high value, 4 worlds each. Of 28 cases, 27 stayed stable. The dangerous one is how soon firms cut pay:

| Months fully staffed before a pay cut | Stable worlds | Average unemployment |
|---|---|---|
| 6 | 0 of 4 | 64% |
| 9 | 0 of 4 | 46% |
| 12 | 3 of 4 | 2% |
| 18 | 4 of 4 | 0.5% |
| 24 (published) | 100 of 100 | 1% |

With all settings changed at once inside the ranges, and pay-cut patience kept at 18 to 48 months, 34 of 40 random mixes were stable. The rule from now on: keep patience at 18 or more, and retest whenever several settings change together.

**Worth knowing**
- The economy is very calm. In 100 worlds the average price stayed between 1.00 and 1.05 of its start. Real booms and busts need credit, investment and failures, which are stage 2.
- The markup of 2.01 with 50 firms may reflect weak competition for workers as well as for shoppers. The test cannot separate them.
- Unit tests: 30 of 30 pass. Speed: about 13 milliseconds per virtual month on one processor core, or about 15 seconds per 100 years.
