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

## Stage 2 test plan, fixed 24 December 2026 before these tests were run
Stage 2 adds machines, one bank, loans, failures, a government and a central bank. Its rules and starting values were chosen on trial worlds (seeds 1 to 30), looking at stability, unemployment, inflation and the size of cycles. The tests below use other seeds. Cycle measures use quarterly data with the slow trend removed (Hodrick-Prescott, 1600), 50 years after a 20-year warm-up, 40 worlds.

| ID | Set-up | Pass mark |
|---|---|---|
| E1 | Every deposit, loan, bond, bank account and good, every month of every run | No error |
| E8a | Firms ranked by debt share | The most indebted quarter fails more often in the next month than the least indebted quarter |
| E8b | Owners may leave firms with 40%, 20% or 10% net worth | Failures rise at each step |
| E10a | Swings compared with output | Investment swings more, consumption less, in 90% of worlds |
| E10b | Persistence of output between quarters, no scripted shock | At least 0.5 on average (0.68 in ASSENZA15's simulation, 0.85 in its data) |
| E11 | Failures and output | Negative link, 95% interval below zero. No month with more than 20% of firms failing in 95% of worlds |
| E6 | Switch off lending, benefits or the interest-rate rule | No loans and fewer machines; larger output swings; constant rate. Accounts stay exact |
| P1 | Policy rate raised 1 point once, against the same world without it, 60 pairs | Investment and output lower over the next 3 years, 95% interval below zero |
| P2 | Average inflation, target 2% | Between 0% and 4% in 90% of worlds |
| E13 | 100 worlds of 100 years after a 20-year warm-up | At least 95 with no month above 20% unemployment and average inflation between −2% and 6% |
| E14 | Deposits cut to a tenth, bank capital wiped out, output per worker halved, policy rate 20%, 90% out of work | No impossible value for 10 years. Outcomes reported |
| Rules | The Assenza price rule, spending rule, and both, with banks | Reported by the E13 mark, 8 worlds each |

**Gate for stage 3:** E1, E10a, E10b, E11 and E13.

**Stopped first run, 24 December 2026.** The first final run was stopped after the extreme-condition and cycle tests because the second showed 55% of firms failing each year, with the least indebted failing most. Two causes were found. A small shop with slightly less than one work place produced nothing and failed every month, which was a coding fault. Machine makers held too little cash for their irregular orders. Output now falls in proportion to machines, and makers keep three months of pay (`ADAPTED`; precautionary cash follows CAIANI16, the amount is hypothetical). The pass marks were not changed, and the whole set was rerun on unused seeds.

## Stage 2 results, 24 December 2026
Code: `research_prototype/run_stage2.py`. Numbers: `results_stage2.json`. **The gate for stage 3 is not met: E10a missed its mark. Business failures also do not work as intended. Uncalibrated and not empirically validated.**

| ID | Result | Verdict |
|---|---|---|
| E1 | No accounting error in any run | Pass |
| E8a | Monthly failure rate 0.0097% for the least indebted quarter and 0.0098% for the most indebted. Too few failures to tell apart | **Fail** (higher on paper, no real difference) |
| E8b | Failures 1.7%, 1.0%, 1.0% a year as owners may leave less net worth | **Fail**, wrong direction |
| E10a | Investment swings more and consumption less in 85% of worlds. On average investment swings 24.9 times as much as output, consumption 0.89 times | **Fail**, mark 90% |
| E10b | Output persistence 0.78 (0.77 to 0.79), without scripted shocks | Pass |
| E11 | Link between failures and output −0.06 (−0.09 to −0.04). No month above 20% of firms | Pass, but the link is tiny |
| E6 | No lending: machines fall 56% and unemployment averages 23%. No benefits: output swings 0.85% against 0.70%. Fixed rate stays fixed | Pass |
| P1 | A 1-point rate rise lowers investment 3.9% (2.5 to 5.4) and output 0.29% (0.16 to 0.42) over 3 years | Pass |
| P2 | Inflation averages 1.1%, inside 0% to 4% in every world | Pass |
| E13 | 100 of 100 worlds stable. Unemployment averages 0.9%, highest month 7.6%. Inflation 1.1% | Pass |
| E14 | No impossible value. Deposits cut to a tenth: 73% unemployment ten years later. Output per worker halved: prices rise 2.2 times and up to 77 of 110 firms fail in a month, with a large bank rescue. The economy recovers from lost bank capital, a 20% rate and 90% unemployment, down to 6%, 1% and 7% unemployment | Pass, with one collapse |

**Earlier rules, retested with banks.** The ASSENZA15 spending rule now works: 8 of 8 worlds stable. Its price rule still fails in 0 of 8, with 82% unemployment, and 89% with both. So the lack of banks was the cause for spending but not for prices.

**What is not good enough**
1. **Shops almost never fail:** about 0.1% a year. Most failures are machine makers short of cash. A shop's price always covers its cost, and each cost rise is passed on.
2. **Investment is too jumpy.** 24.9 times output, against 10.6 in ASSENZA15's simulation and 4.5 in its data. With 100 shops buying machines at random moments, single purchases move the total.
3. **Booms and busts are mild.** Output swings by about 0.7% around its trend, against 1.7% in ASSENZA15's data.
4. **The central bank rule does not calm this economy.** With a fixed rate the swings were smaller, 0.53% against 0.70%.

**Safe settings.** Nineteen settings, each low and high, 4 worlds of 40 years. Of 38 cases, 34 were fully stable.

| Setting | Unsafe value | Result |
|---|---|---|
| Spending from savings, per month | 6% (8% used) | 0 of 4 stable, 33% unemployment |
| Spread of shop productivity | 0.2 (0 used) | 1 of 4 stable. The same small shops fail again and again |
| Loan repayment, per month | 3% (1.7% used) | 2 of 4 stable |
| Bank risk limit | 0.0005 (0.002 used) | 2 of 4 stable |

The first row matters most, because that value is hypothetical. The second does too: 0.2 is about what US data suggest [FOSTER08], so this version cannot yet handle realistic differences between firms. Buying machines only every 25 months on average (`invest_chance` 0.04) stayed stable but left 17% of demand unmet, with shops failing repeatedly.

**Faults found while building.** Interest on government debt piled up inside the bank and starved households, which caused lasting depressions in trials. Fixed. Two more are described in the stopped first run above.

Unit tests: all pass, 37 in total. Stage 1 results are unchanged by the stage 2 code, checked on one seed month by month.

## Stage 2 repair: test plan, fixed 24 December 2026 before these tests were run
**Changes, chosen on trial worlds (seeds 20 to 39).** Households use the published CAIANI16 spending values (0.38581 of income, 0.25 of deposits per quarter), which were found in a [conference version of the paper](https://www.siecon.org/sites/default/files/oldfiles/uploads/2015/10/Caiani.pdf). Shops differ in productivity as in US data (0.2, FOSTER08). A failed shop closes, its staff lose their jobs, and new owners start again with their own productivity. Machines age when idle. Shops price on normal output, so a slump squeezes profit. Every shop reviews its machines monthly and closes half the gap. Owners may leave net worth as low as 10%.

All stage 2 marks above still apply, on seeds not used before. These are added:

| ID | Test | Pass mark |
|---|---|---|
| F1 | Shop failures a year | 1% to 11.4%. The top is the highest yearly closure rate for Malaysian firms in 2017 to 2022 ([DOSM](https://www.dosm.gov.my/portal-main/release-content/business-demography-2022)), which includes closures that are not failures |
| F2 | Most indebted quarter of shops against the least indebted | Fails at least 1.5 times as often |
| F3 | Shop failures and output growth in the same quarter | Negative link, 95% interval below zero |
| F4 | Investment swings against output | 2 to 8 times. US data give about 4.5, DOSI10's model about 5.8. Trials gave about 9, so a miss is expected |

**Stopped second run.** The first repaired version passed F1 to F3 but failed E10a (67.5% of worlds) and F4 (10.6 times). It was stopped, and three things changed on trial worlds: machines last the 20 quarters used in CAIANI16, which makes investment a realistic share of output; starting prices cover full cost; and the bank keeps its profit while it is turning borrowers away. Without the last, a lending freeze could empty the economy. Starting debt became 2.5 months of income and owners may leave 5% net worth. The marks did not change, and the final run uses unused seeds.

**Stopped third run.** This version passed F1 to F4 but was less stable: 38 of 40 worlds in one test and 7 of 8 in two others, and E10a reached 75%. It was stopped before the 100-year test. Taxes were rising during slumps to pay for benefits, which deepened them. The tax rate now follows benefit costs over 10 years instead of 3, and starting debt is 2.9 months of income. These were chosen on trial seeds 50 to 67. The marks did not change, and the final run again uses unused seeds.

## Stage 2 repair: results, 24 December 2026
Code: `research_prototype/run_stage2.py`. Numbers: `results_stage2_repaired.json`; the first version's numbers stay in `results_stage2.json`. **The gate is missed by one mark, E10a. P1 also missed. Uncalibrated and not empirically validated.**

| ID | First version | Repaired version | Verdict |
|---|---|---|---|
| F1 Shop failures a year | 0.07% | 1.1% | Pass, near the lower limit |
| F2 / E8a Most against least indebted quarter | About equal | 0.36% against 0.017% a month, 21 times | Pass |
| E8b Failures as owners may leave 40%, 20%, 10% net worth | Wrong direction | 0.03%, 0.24%, 0.66% a year | Pass |
| F3 Shop failures and output growth | Not measured | −0.10 (−0.12 to −0.09) | Pass, but weak |
| E11 Failures and output level | −0.06 | −0.05 (−0.08 to −0.03). No month above 20% of firms | Pass, but weak |
| F4 Investment swings against output | 24.9 times | 5.8 times (5.6 to 6.0) | Pass. US data about 4.5 |
| E10a Investment swings more and consumption less, share of worlds | 85% | 82.5%. Consumption averages 0.87 times output (0.84 to 0.91) | **Fail**, mark 90% |
| E10b Persistence of output | 0.78 | 0.72 (0.70 to 0.73) | Pass |
| Size of output swings | 0.7% | 1.6% (1.58 to 1.69). ASSENZA15's US data: 1.7% | For information |
| P1 Rate up 1 point | Investment −3.9%, output −0.29% | Investment −1.8% (−2.4 to −1.1). Output −0.13% (−0.45 to 0.20) | **Fail** for output |
| P2 Inflation between 0% and 4% | All worlds | 95% of worlds, average 0.4% | Pass, below the 2% target |
| E1 Accounting | No error | No error | Pass |
| E6 Switches | Worked | No lending: the economy empties. No benefits: 3 of 8 worlds stable. Shops alike: output swings fall from 1.7% to 1.1%. Fixed rate: 1.5% against 1.7% with the rule | Pass |
| E13 100 worlds of 100 years | 100 stable | 98 stable. Unemployment averages 1.8%, highest month 42.7% | Pass |
| E14 Extreme conditions | One collapse | Ten years later: 35% unemployment after losing nine tenths of deposits, 65% after output per worker halves, 5% after bank capital is lost, 1% after a 20% rate, 2% after 90% lose their jobs | Pass, with two depressions |

In one E14 world the average markup was undefined for two months because no shop had staff. That is a missing statistic, not an impossible balance.

**Read these results with care.** This is the fourth version put to the final tests. Three earlier runs were stopped and the rules changed, each time with new seeds but the same marks. Repeated attempts make a pass easier to reach by luck, so work stopped here instead of adjusting again for E10a.

**What the repair shows**
- Realistic differences between shops now fit. They used to break the economy.
- Lending and benefits are vital. Without either, most or all worlds collapse.
- **The central bank still does not calm the economy**, and its effect on output cannot be told from zero.
- Price rules from ASSENZA15 and CAIANI16 fail in all 8 worlds each when placed in this economy. The CAIANI16 rule was adapted to months by us, so this says our combination fails.
- ASSENZA15's spending rule also works, with more shop failures (3.7% a year).
- The former hypothetical spending numbers are replaced by published ones.

**Safe settings.** 46 cases, 4 worlds of 40 years each. 38 were fully stable. The others:

| Setting | Stable worlds | Average unemployment |
|---|---|---|
| `machine_months=14.0` | 3 of 4 | 25% |
| `target_use=0.95` | 0 of 4 | 22% |
| `min_worth=0.0` | 3 of 4 | 28% |
| `risk_limit=0.0005` | 0 of 4 | 67% |
| `bank_capital=0.08` | 0 of 4 | 58% |
| `resale=0.25` | 2 of 4 | 51% |
| `rate_response=1.0` | 3 of 4 | 3% |
| `skill_spread=0.3` | 1 of 4 | 10% |

The three with the highest unemployment all limit bank lending: low bank capital, a strict risk limit, and little recovered from failed shops. The likely reason is that shops then cannot replace machines, but this was not tested separately.

Unit tests: 37 of 37 pass.

## Stage 3, share market: test plan, fixed 25 December 2026 before these tests were run
Approved by chumo on 25 December 2026. Code: `research_prototype/run_stage3.py`. Trials used other seeds (1 to 5 and 90,000 to 90,999). The final tests use seeds from 61,000 that were not used before. Unless stated, each world runs 300 months first, then is measured for 50 years.

**Changes made during trials**
- The market opens after 20 years, once the companies' profits have settled.
- Investors first valued companies on the last 12 months of profit. Buying recent winners then beat the market by about 10 percentage points a year, because the news reached prices late. Investors now fit a forecast to past company reports every year.
- A first version gave single shares shocks 2.3 times as large as the shared ones, to match the published split of variance. Buying cheap shares then beat the market by 28 points a year and never lost over five years. Single-share shocks are now 0.35 times the shared ones.

| ID | Test | Pass mark | Basis |
|---|---|---|---|
| M1 | Every share and every ringgit in the share market, every month of every run. Real side with the spending link off, 8 worlds | No error. Real side identical to stage 2 | Identity |
| M2 | Large daily moves | Tail index between 2.5 and 5, and excess kurtosis above zero, in 90% of worlds. Six real indices give 3.2 to 3.7 | SCHWES14 |
| M3a | Lasting turbulence | Size of daily moves still related after 100 days, and less than after 1 day, in 90% of worlds | SCHWES14, CONT01 |
| M3b | Strength of that link after 100 days | Average between 0.07 and 0.12, as in six real indices. Trials gave 0.045, so a miss is expected | SCHWES14 |
| M4 | Today's return says little about tomorrow's | Link below 0.05 in size in 90% of worlds | CONT01 |
| M5 | Prices follow company value loosely | Within a factor of two of value at least 90% of the time. Yearly price swings larger than value swings. Five-year changes linked, 95% interval above zero | BLACK86, SHILLER81 |
| M6 | No easy profit after costs, for five simple rules | Average gain over the index below 4.4% a year, the published gap between cheap and dear US shares. Each rule loses to the index in at least 10% of five-year periods | HOU14 |
| M7 | Single shares move mostly on company news | News variance at least twice the variance of mispricing | VUOLT02 |
| M8 | Market-wide part of a share's daily variance | 0.10 to 0.28. US data gave 0.16, or 0.28 with industries. Trials gave 0.42, so a miss is expected | CLMX01 |
| M9 | Shares of companies that fail | Fall against the market in the year before, 95% interval below zero | Theory |
| M10 | E7, liquidity | The same sale moves prices further when the dealer has lost most of its cash, 95% interval above zero | COMFOR10 |
| M11 | Prices fall by 30% in one of two twin worlds | Household purchases drop over the next year, 95% interval below zero. No effect with the link off | CHORNEN21 |
| M12 | E14, extreme conditions | No impossible value for 10 years. Outcomes reported | None |
| M13 | E13, 100 worlds for 95 years after the market opens | At least 95 with no month above 20% unemployment, average inflation between −2% and 6%, and the market never beyond a factor of four from value | GUALDI15 |

**Gate for stage 4:** M1, M2, M3a, M5, M6 and M13. These cover the approved wording: prices follow company value loosely, heavy tails and lasting turbulence, no free money.

## Stage 3, share market: results, 25 December 2026
Numbers: `research_prototype/results_stage3.json`. **Gate for stage 4: met.** M3b and M8 are missed, as the trials suggested. Uncalibrated and not empirically validated.

| ID | Result | Verdict |
|---|---|---|
| M1 | No accounting error in any run. Real side identical in 8 of 8 worlds with the link off | Pass |
| M2 | Tail index 3.92 (3.86 to 3.98). In range in 100% of worlds | Pass |
| M3a | Link in the size of daily moves: 0.15 after 1 day, 0.12 after 20, 0.048 after 100. As required in 100% of worlds | Pass |
| M3b | 0.048 (0.043 to 0.052) after 100 days, against 0.07 to 0.12 in real indices | **Fail**, as expected |
| M4 | Link between one day and the next 0.009 (0.006 to 0.013). Small enough in 100% of worlds | Pass |
| M5 | Within a factor of two 100.0% of the time. Yearly price swings 2.5 (2.4 to 2.6) times value swings. Five-year link 0.51 (0.46 to 0.56) | Pass |
| M6 | See the table below | Pass |
| M7 | News variance 8.3 (7.9 to 8.7) times mispricing variance | Pass |
| M8 | Market-wide part 0.43 (0.41 to 0.44), against 0.10 to 0.28 | **Fail**, as expected |
| M9 | -26 (-29 to -24)% against the market in the year before failure | Pass |
| M10 | The same sale: -10.1% with a healthy dealer, -13.3% with a weak one. Difference -3.1 points (-3.8 to -2.4) | Pass |
| M11 | Purchases over the next year -2.4% (-2.8 to -2.1). Exactly zero with the link off | Pass |
| M12 | No impossible value. Largest lasting effect: losing half of all deposits leaves 14% unemployment ten years later | Pass |
| M13 | 97 of 100 worlds stable. Unemployment averages 2.0%, highest month 22.5%. Inflation 0.3% | Pass |

**M6, five simple rules for a small outsider, after costs of 0.25% a trade (hypothetical).**

| Rule | Gain over the index a year | Five-year periods that lose to the index |
|---|---|---|
| Recent winners | +0.1 points | 53% |
| Last month's losers | -6.6 points | 98% |
| Cheapest against value | +2.4 points | 16% |
| Equal split | +0.3 points | 40% |
| Daily trend | -29.7 points | 100% |

The cheap-share rule uses the exact company value that investors use. A player who can work this value out has a real but uncertain advantage. The index itself returned 7.4 (7.0 to 7.9)% a year including dividends, with a worst year of -39% on average, and fell by at least 20% about 16 times a century.

**Switching parts off (8 worlds each).**

| Setting | Daily swing | Tail index | Turbulence after 100 days | Largest gap from value |
|---|---|---|---|---|
| All on | 1.10% | 3.9 | 0.048 | 1.8 times |
| No switching | 1.30% | 5.6 | 0.022 | 3.4 times |
| No trend followers' pull | 1.11% | 3.9 | 0.049 | 1.8 times |
| Slow news | 1.14% | 3.9 | 0.051 | 2.1 times |
| Steady dealer | 0.99% | 3.9 | 0.058 | 1.7 times |
| No shock in single shares | 1.10% | 3.9 | 0.050 | 1.8 times |

Switching between the two groups is what creates heavy tails and lasting turbulence. **The pull of past price changes itself makes almost no difference.** Turbulence comes from investors changing sides and from the larger random orders of trend followers, so the game should not say that chasing trends causes crashes here.

**Strength of the link from share wealth to spending (8 worlds each).**

| Spending per ringgit of share wealth a year | Stable worlds | Swing in household purchases |
|---|---|---|
| 0.0 | 100% | 1.5% |
| 0.016 | 100% | 1.9% |
| 0.032 | 100% | 2.3% |
| 0.064 | 50% | 3.4% |

**Effect on stage 2 results, checked afterwards without a pass mark (16 worlds each).** With the link on, output swings are 1.8% against 1.7% without it. Investment swings 6.0 times as much as output (was 5.9), consumption 1.23 times (was 0.89). The stage 2 mark that was missed, E10a, is reached in 12% of worlds with the link and 81% without. US output swings are about 1.7%.

**This is a new fault.** In real data, consumption swings less than output. On 8 trial worlds, a reaction spread over 12 months lowered the ratio from 1.17 to 0.98, and one spread over 24 months to 1.04. Neither is a full repair, so the tested version was kept unchanged.

**Safe settings.** 32 cases, 4 worlds of 40 years each. 31 were fully stable. The others:

| Setting | Stable worlds | Highest unemployment | Largest gap from value |
|---|---|---|---|
| `trend_pull=0.75` | 3 of 4 | 23% | 1.7 times |

Unit tests: 50 of 50 pass.

## Stage 3 repair, household spending: test plan, fixed 25 December 2026 before these tests were run
Chosen by chumo on 25 December 2026. Code: `run_stage3.py`. Trials used seeds 91,000 to 95,999. The final tests use seeds from 65,000 that were not used before.

**Cause.** The first version counted rising profits twice. Shares yield about 7.3% a year in dividends and households spend 38.6% of income, so one more ringgit of lasting company value already adds about 2.8 sen of spending a year through dividends. That is close to the published 3.2 cents [CHORNEN21], which was then added on top.

**New rule.** Only the gap between price and company value adds spending, because dividends already carry the rest.
- Owners treat 23% of the gap as lasting. This follows from the model: gaps close at about 20% a year, and at a 6.1% yearly return a gain that fades this fast is worth 6.1/(6.1 + 20.4) of a lasting one. US consumption hardly responds to passing changes in wealth [LETLUD04].
- The reaction builds up slowly: 71% of the old reaction is left after a quarter [CAROTS11].

Also tried on trial worlds: only a slower reaction, reacting to company value as well, and slower reactions to income. None did better.

| ID | Test | Pass mark |
|---|---|---|
| H1 | Swings of household purchases against output, link on, 40 worlds | Average below 1, with the whole 95% interval below 1 |
| H2 | The same worlds with and without the link | The increase caused by the link has a 95% interval that ends below 0.10 |
| H3 | E10a from stage 2 | At least 90% of worlds. Trials gave 75% to 92%, so a miss is likely |
| M11 | Prices fall 30%, 160 pairs of worlds | Purchases drop over the next year, 95% interval below zero |
| M1 to M9, M12, M13 | As in the stage 3 plan above | Unchanged |

M10 and the switch-off tests are not repeated, because the investors and the dealer have not changed.

**Gate for stage 4:** H1, H2 and the stage 3 gate (M1, M2, M3a, M5, M6, M13).

**Stopped run and one more repair, 25 December 2026.** In one extreme world (half of all deposits lost), nearly all companies lost money in the same quarter. The value formula divided by an average profit close to zero, and the share index rose millions of percent in a day. The number was finite, so M12 as written would have passed it. The run was stopped before the 100-world test. Average profit used for scaling can no longer fall below 25% of its ten-year average (`ADAPTED`). M12 is now stricter: no day may move the index by more than 50%. The same limit is reported for every long run and safe-settings case. All tests start again on the same seeds, because the change should only matter in deep slumps, and equal results elsewhere will show that. The stage 3 results above came from the version with this fault. Their worst single day was a fall of 10%, but their largest daily rise was not recorded.

## Stage 3 repair, household spending: results, 25 December 2026
Numbers: `research_prototype/results_stage3_repaired.json`. The first version's numbers stay in `results_stage3.json`. **Gate for stage 4: met.** Uncalibrated and not empirically validated.

| Test | First version | Repaired version | Verdict |
|---|---|---|---|
| H1 Household purchases against output | 1.23 | 0.88 (0.84 to 0.91) | Pass |
| H2 Increase caused by the link | 0.34 | 0.00 (-0.04 to 0.05) | Pass |
| H3 / E10a | 12% of worlds | 95% of worlds, and 85% without the link | Pass |
| M11 Prices fall 30% | −2.4% | -0.36 (-0.45 to -0.28)% of purchases over a year | Pass |
| M1 Accounts, real side unchanged with the link off | Pass | No error, 8 of 8 worlds | Pass |
| M2 Tail index | 3.92 | 3.89 (3.83 to 3.95), 100% of worlds in range | Pass |
| M3a Turbulence after 100 days | 0.048 | 0.042 (0.037 to 0.048), 98% of worlds | Pass |
| M3b The same, 0.07 to 0.12 | Fail | 0.042 (0.037 to 0.048) | **Fail** |
| M4 Link between days | 0.009 | 0.008 (0.005 to 0.011) | Pass |
| M5 Loosely follows value | Pass | within a factor of two 100.0% of the time; swings 3.0 times value; five-year link 0.48 | Pass |
| M6 No easy profit | Pass | recent winners -0.4 points, loses 58%; last month's losers -7.5 points, loses 100%; cheapest against value +2.3 points, loses 18%; equal split +0.2 points, loses 43%; daily trend -29.8 points, loses 100% | Pass |
| M7 Company news against mispricing | 8.3 | 8.6 (8.1 to 9.1) | Pass |
| M8 Market-wide part of variance | 0.43 | 0.42 (0.41 to 0.44) | **Fail** |
| M9 Before failure | -26% | -24 (-26 to -22)% | Pass |
| M12 Extreme conditions | Pass | Largest daily move 10%, limit 50%. Half of deposits lost: 10% unemployment ten years later | Pass |
| M13 100 worlds, 95 years | 97 stable | 96 stable. Unemployment 2.1%, highest month 65.5%. Inflation 0.3%. Largest daily rise 9% | Pass |

With the link on, output swings 1.65 (1.59 to 1.71)% and investment swings 5.8 (5.6 to 6.0) times as much as output. Without the link: 1.61 (1.55 to 1.67)% and 5.6 (5.3 to 5.9).

**Read H3 with care.** Trials gave 75% to 92% of worlds, and the same 40 worlds without the link give 85%, below the mark. The link should not improve this result, so part of the 95% may be chance.

**One world collapsed.** Unemployment reached 65.5% in one of the 100 long worlds. Four worlds in all passed the 20% limit. The cause was not studied.

The spending and share price results are identical before and after the profit-scaling repair, so that repair only acts in deep slumps.

Largest daily rise in any safe-settings case: 10%.

**Strength of the link (8 worlds each).**

| Spending per ringgit a year | Stable worlds | Swing in household purchases |
|---|---|---|
| 0.0 | 100% | 1.6% |
| 0.032 | 100% | 1.5% |
| 0.064 | 100% | 1.7% |
| 0.128 | 100% | 1.7% |

**Safe settings.** 36 cases, 4 worlds of 40 years each. 36 were fully stable.

Unit tests: 52 of 52 pass.

## Stage 4, homes, rent and mortgages: test plan, fixed 26 December 2026 before the final runs
Trials used seeds from 93000. Final runs use seeds from 71000, not used before. The home market opens after 20 years and nothing is measured for the next 10. "Change" means pairs of worlds with the same seed. Trials already showed roughly what to expect, so a pass shows the results hold on new worlds. It is not independent evidence.

| ID | Test | Pass mark |
|---|---|---|
| R1 | Accounts and separation, 8 worlds | No accounting error in any run. With homes closed, every stage 3 series is identical |
| R2 | 5% more homes, 24 pairs | Average price falls, 95% interval below zero |
| R3 | Mortgage rate one point higher, expectations off, 24 pairs | Average price falls, 95% interval below zero, and the average fall is 1.8% to 13%, the span of estimates in [GLAGOTGYO13] |
| R4 | Loans limited to 3 years of income, 24 pairs | Average price falls, 95% interval below zero |
| R5 | Buyers and landlords expect no growth, 24 pairs | Yearly price swings shrink by at least a third, 95% interval below zero |
| R6 | Size of three-year price changes, 40 worlds | Average standard deviation 0.10 to 0.30. United States: about 0.20 [GLAGYO06] |
| R7 | Momentum and reversal, 40 worlds | Year-to-year link 0.2 to 0.7, and the five-year link below zero, both on average with intervals inside |
| R8 | The rest of the economy, 40 worlds | Household purchases swing less than output on average, 95% interval below 1. Average unemployment below 5% |
| R9 | Loan limits also calm prices (R4 worlds) | Yearly swings shrink, 95% interval below zero. BAPTISTA16 finds this. Trials were unclear |
| R10 | More landlords make prices swing more (landlords doubled) | Yearly swings grow, 95% interval above zero. BAPTISTA16 finds this. Trials did not, so a miss is likely |
| R11 | Six extreme shocks, 4 worlds each | No error, every series finite |
| R12 | 100 worlds, 85 years after the first 10 | At least 95 with unemployment never above 20% and inflation between −2% and 6% |

**Gate for stage 5:** R1, R2, R3, R4, R5, R11 and R12. Safe settings (30 settings, low and high) are reported without a mark.

## Stage 4, homes, rent and mortgages: results, 26 December 2026
Numbers: `research_prototype/results_stage4.json`. **Gate for stage 5: met.** Uncalibrated and not empirically validated.

| ID | Test | Result (95% interval) | Verdict |
|---|---|---|---|
| R1 | Accounts and separation | No accounting error, 8 of 8 worlds identical | Pass |
| R2 | 5% more homes | Price -22.0 (-23.7 to -20.3)% | Pass |
| R3 | Mortgage rate one point higher | Price -4.6 (-5.5 to -3.6)%. With expectations on: -3.0 (-4.7 to -1.2)% | Pass |
| R4 | Loans at most 3 years of income | Price -25.7 (-27.4 to -24.0)% | Pass |
| R5 | No expected growth | Yearly swing falls from 15.7% to 6.8% | Pass |
| R6 | Three-year price changes | 0.23 (0.21 to 0.25) | Pass |
| R7 | Momentum and reversal | 0.31 (0.27 to 0.34); five-year link -0.76 (-0.80 to -0.72) | Pass |
| R8 | Rest of the economy | Purchases 0.95 (0.91 to 1.00) times output, close to the limit. Unemployment 2.4 (2.3 to 2.5)% | Pass |
| R9 | Loan limits calm prices | Swing changes by -6.3 (-8.2 to -4.4) points | Pass |
| R10 | Twice the landlords | Swing changes by -2.4 (-4.7 to -0.1) points, the wrong direction. Halving them also lowers it | **Fail** |
| R11 | Extreme shocks | All finite. Largest monthly price move 66% (log). Half of deposits lost: 24% unemployment ten years later | Pass |
| R12 | 100 worlds, 85 years | 100 stable. Highest unemployment in the worst worlds: 17%, 16%, 15%, 15% | Pass |

**The housing market in the 40 normal worlds.** Prices average 6.2 years of average income. 80% of households own their home, 14% rent and 6% have no home of their own. Rent yields 4.4% a year. Homes for sale have been listed for 8 months on average. The bank takes 0.004 homes per 1,000 a year.

**Supply is too strong.** 5% more homes lower prices by about 22%. The UK government estimate is about 2% for each 1%, so about 10% [GLEESON23]. More homes also made prices swing more here (+7 points a year). The cause was not studied.

**Household spending swings too much over long periods.** R8 passes on its 40 worlds of 40 years, but in the 100 worlds of 85 years purchases swing 1.04 (1.02 to 1.06) times as much as output. The mark did not cover those worlds. A check added afterwards, on 16 new pairs of 85 years, gives 1.04 (0.99 to 1.10) with homes and 0.91 (0.86 to 0.96) without, a difference of 0.13 (0.05 to 0.21). So homes cause it. Read R8 as not settled.

**Trial history.** About a dozen versions were tried on trial worlds before the plan was fixed. The published settings alone caused collapse or left homes unsold for years. The savings release rule, the price cut rule and the four-year look-back were chosen on those worlds, partly to bring price swings near the US size, so R6 and R12 are weak evidence.

**Safe settings.** 60 cases, 4 worlds of 30 years each. 60 were fully stable.

Unit tests: 60 of 60 pass.

## Stage 4 repair, spending swings and unpaid mortgages: test plan, fixed 26 December 2026 before the final runs
Approved by chumo on 26 December 2026.

**Cause of the spending fault.** Interest on home savings was paid out as cash and counted as income. The central bank raises rates in booms, so this added spending in booms. **Repair:** interest now stays in savings and comes out gradually with the other savings.

**Cause of the mortgage fault.** Nothing ever went badly wrong for a borrower. In US data about 94% of defaults on homes worth less than the loan need a life event such as job loss, illness or divorce [GANNOE23]. **Repair (`ADAPTED`):** each year 5% of households have a personal crisis for 6 to 24 months. It takes 80% of their income while it lasts, and 80% of their money and savings at the start. The money goes to other households, who provide help and services. The yearly chance follows US data in which about 10% of households lose at least half their income over two years [DYNELSI12]. The 80% and the 12 missed payments before repossession were chosen on trial worlds so that arrears come near the UK level, so S2 and S3 are not independent evidence. Owners with positive equity try to sell after three missed payments. The bank sells at 27% below the usual price [CAMGIGPAT11].

Trials used seeds 95000 to 96999. Final runs use seeds from 75000, not used before.

| ID | Test | Pass mark |
|---|---|---|
| S1 | Household purchases against output, 100 worlds of 85 years | Average below 1, with the whole 95% interval below 1 |
| S2 | Home loans with a missed payment, 40 worlds | Average 0.3% to 3%. UK: 0.92% at the end of 2025 [UKFIN25]. US, 2009: 2.7% to 5.8% [GERARDI18] |
| S3 | Homes taken by the bank a year, 40 worlds | Average 0.2 to 4 per 1,000 homes. UK: about 0.55 per 1,000 mortgages, from one quarter times four [UKFIN25] |
| S4 | No personal crises, 24 pairs | Arrears fall by at least 90%, 95% interval below zero |
| S5 | Smaller loans, at most 3 years of income, 24 pairs | Arrears fall, 95% interval below zero |
| S6 | Policy rate jumps to 20%, 4 worlds | Bank losses on homes over ten years are larger than in the same worlds without the shock |
| R1 to R12 | As in the stage 4 plan above | Unchanged. R10 is expected to fail again |

**Gate for stage 5:** S1 to S5 and the stage 4 gate (R1, R2, R3, R4, R5, R11, R12).

**Known before the final runs.** One of 12 long trial worlds collapsed to 84% unemployment. Prices fell while the interest rate was already zero, home prices dropped and debts grew heavier. Such traps are described in economics, but this one lasted because nothing in the model ends it.

## Stage 4 repair: results, 26 December 2026

> **Later correction.** Stage 5 found a lease fault in this version. The main results were rerun after the fix and are almost unchanged. See the end of the stage 5 results.
Numbers: `research_prototype/results_stage4_repaired.json`. The first version's numbers stay in `results_stage4.json`. **Gate for stage 5: met.** Uncalibrated and not empirically validated.

| ID | Test | Result (95% interval) | Verdict |
|---|---|---|---|
| S1 | Household purchases against output, 100 long worlds | 0.90 (0.88 to 0.92). Before: 1.04 (1.02 to 1.06) | Pass |
| S2 | Home loans with a missed payment | 0.89 (0.88 to 0.91)%. Before: 0.0008% | Pass |
| S3 | Homes taken by the bank, per 1,000 a year | 1.61 (1.54 to 1.67). Before: 0.004 | Pass |
| S4 | No personal crises | Arrears fall by 100% | Pass |
| S5 | Loans at most 3 years of income | Arrears change by -0.64 (-0.70 to -0.59) points, from 0.75% | Pass |
| S6 | Policy rate 20% | Bank losses 4.1% of a year's income over ten years, 0.6% without the shock | Pass |
| R1 | Accounts and separation | No accounting error, 8 of 8 worlds identical | Pass |
| R2 | 5% more homes | Price -26.5 (-28.0 to -24.9)% | Pass |
| R3 | Mortgage rate one point higher | Price -3.9 (-5.1 to -2.6)% | Pass |
| R4 | Loans at most 3 years of income | Price -28.3 (-29.5 to -27.1)% | Pass |
| R5 | No expected growth | Yearly swing falls from 13.5% to 5.7% | Pass |
| R6 | Three-year price changes | 0.17 (0.15 to 0.19) | Pass |
| R7 | Momentum and reversal | 0.21 (0.17 to 0.25); five-year link -0.63 (-0.69 to -0.57) | **Fail** |
| R8 | Rest of the economy, 40 worlds | Purchases 0.79 (0.75 to 0.82) times output. Unemployment 2.9 (2.8 to 3.0)% | Pass |
| R9 | Loan limits calm prices | Swing changes by -5.6 (-8.0 to -3.3) points | Pass |
| R10 | Twice the landlords | Swing changes by 0.3 (-2.4 to 3.0) points | **Fail** |
| R11 | Extreme shocks | All finite. Half of deposits lost: 20% unemployment ten years later | Pass |
| R12 | 100 worlds, 85 years | 97 stable. Highest unemployment in the worst worlds: 21%, 21%, 21%, 19%, 19%, 18% | Pass |

**Heavier borrowing is now riskier.** With a deposit of at least 30%, arrears change by -0.63 (-0.68 to -0.57) points and home prices by -40.5 (-42.7 to -38.4)%.

**Bank losses stay small in normal times:** 0.009% of yearly income a year on average in the long worlds. UK arrears count loans at least 2.5% behind, while this test counts any missed payment, so the comparison is loose. The bank takes homes about three times as often as in the UK data.

**Supply is still too strong.** 5% more homes lower prices by about 26%, against about 10% in the UK estimate [GLEESON23].

**Safe settings.** 66 cases, 4 worlds of 30 years each. 66 were fully stable.

Unit tests: 61 of 61 pass.
## Stage 5, several banks, crises and innovation: test plan, fixed 26 December 2026 before the final runs

Eight banks open in month 240, each with its own clients and capital, and lend to each other. Machine makers start research in the same month. Measured from month 360. Final seeds 80000 to 81099 have not been used before.

| Test | What is measured | Pass mark |
|---|---|---|
| T1 | Accounts and separation, 8 worlds | No accounting error in any run. With several banks and research switched off, every stage 4 series is identical |
| T2 | Growth of productivity, 40 worlds of 40 years | Average 1% to 3% a year. Labour productivity grew about 1.6% a year in the United States and the euro area from 1890 to the First World War [BERCETLEC16]. One setting was chosen for this, so a pass is not evidence of realism |
| T3 | Wages keep up, same worlds | Growth of real pay within 0.5 points of productivity growth |
| T4 | System-wide bank crises, same worlds | They happen, but no more than 4 per 100 years, the rate after 1971 in [SCHTAY12]. A crisis means banks with a fifth of all bank assets fail within a year, the closure share in [LAEVAL20] |
| T5 | Output in the two years after a crisis, same worlds | Lower than before, 95% interval below zero, average fall 1% to 15% |
| T6 | The largest bank loses its capital and a tenth of its assets, 40 pairs | At least one other bank fails in most worlds, and output is lower over two years, 95% interval below zero |
| T7 | The same shock when the state covers other banks' losses | No other bank fails |
| T8 | The same shock without two-way loans between banks | Fewer other banks fail, 95% intervals apart |
| T9 | The same shock with twice the bank capital | Fewer other banks fail, 95% intervals apart |
| T10 | Twice the research spending, 24 pairs | Growth rises, 95% interval above zero |
| T11 | No research, 24 pairs | Output per year grows by less than 0.3% |
| T12 | The rest of the economy, 40 worlds | Household purchases swing less than output and investment swings more, 95% intervals on the right side of 1. Average unemployment below 5%. Late home loans 0.3% to 3% |
| T13 | Six extreme shocks, 4 worlds each | No error, every series finite |
| T14 | 100 worlds, 85 years | At least 95 with unemployment never above 20% and inflation between -2% and 6% |
| R7 | Home price momentum, as in stage 4 | Unchanged mark, 0.2 to 0.7. Trials gave about 0.05, so a miss is expected |

**Gate for the next stage:** T1, T4, T6, T10, T13 and T14, which cover "rare but wide failures" and "long-run growth" in the approved roadmap.

**Seen in trials, before these marks were set.**
- The first versions failed. When banks were rescued with little capital, or with rescue money the state never got back, public debt and taxes rose until the economy collapsed. When a weak bank stopped payroll loans, healthy firms failed. Both rules were changed.
- With bank capital of about 4% of assets, 18 or 19 of 24 long worlds stayed stable. At about 5% it was 19 of 20, and 20 of 20 at about 6%. The version tested here uses about 5%. So the capital level was chosen partly for stability.
- Passing each firm's cost savings straight into its prices made slumps more common and was dropped. Wages rising with the inflation target did not help and was dropped too.
- Real pay lagged productivity by about 0.45 to 0.6 points a year in trials, so T3 may fail.
- Trial seeds: 97000 to 98999.

## Stage 5, first version: results, 26 December 2026. Gate missed

Kept on record in `results_stage5_first.json`. Testing stopped after T14 failed, so T6 to T11, T13 and the settings map were not run on this version.

| Test | Result | Verdict |
|---|---|---|
| T1 | 8 of 8 worlds identical to stage 4. But one of the 100 long worlds stopped with an accounting error | **Fail** |
| T2 | 1.59 (1.48 to 1.71)% a year | Pass |
| T3 | Real pay grew 1.08% a year, 0.51 points less than productivity | **Fail** |
| T4 | 0.44 (0.19 to 0.75) crises per 100 years | Pass |
| T5 | -3.5 (-7.5 to 0.5)%, 7 crises | **Fail** |
| T12 | Purchases 0.71, investment 4.6 times output. Unemployment 3.7%. Late loans 0.68% | Pass |
| T14 | 93 of 100 stable. Highest unemployment in the worst worlds: 88%, 83%, 83%, 79%, 50%, 23% | **Fail** |
| R7 | Momentum 0.10 | **Fail**, as expected |

**Three causes, three changes.**
1. **Accounting error, a stage 4 fault.** A tenant who came to own the home they rented could keep the lease and rent a second home. Their money was then used twice. The checks stopped the run. The lease now ends. Stage 4 could have met this too, but none of its final runs stopped on it.
2. **Every bank failing together.** The state now covers further losses between banks once banks holding 35% of all bank assets have failed within a year. Broad state guarantees are among the measures that define a systemic crisis in [LAEVAL20]. The 35% is hypothetical.
3. **Too few machines.** Machine makers' pay fell to about 30% of the average in long runs, so they could not hire, shops ran short of machines, and unemployment rose while customers left empty-handed. A maker with unfilled orders and pay below average now raises pay, as other firms do after an unfilled vacancy.

## Stage 5, repaired version: test plan, fixed 26 December 2026 before the final runs

All marks above stay the same, T1 to T14 and R7. New seeds, 82000 to 83099. The rule for T14 is unchanged.

**Seen in trials.** With changes 1 and 2, 22 of 24 new long worlds were stable. With all three, 24 of 24. Crises became rarer, about 0.25 per 100 years, well below the roughly 2 to 4 seen in real countries. Real pay still lagged productivity by about 0.36 points. This is the second version put through the final tests, so a pass counts for a little less than a first-time pass.

## Stage 5, repaired version: results, 26 December 2026. Gate missed on T14

11 of 15 marks passed. Data: `results_stage5_repaired.json`. Brackets show 95% intervals.

| Test | Result | Verdict |
|---|---|---|
| T1 | 8 of 8 worlds identical to stage 4. Accounting errors in all runs: 0 | Pass |
| T2 | 1.43 (1.34 to 1.52)% a year | Pass |
| T3 | Real pay grew 0.52 points a year less than productivity | **Fail** |
| T4 | 0.94 (0.56 to 1.38) crises per 100 years | Pass |
| T5 | -3.9 (-5.1 to -2.7)%, 15 crises | Pass |
| T6 | 2.8 (2.3 to 3.3) other banks fail. Output -3.0 (-3.6 to -2.4)% over two years, -4.3 (-5.1 to -3.6)% over five | Pass |
| T7 | 0.0 (0.0 to 0.0) other banks fail. Output -1.3 (-1.8 to -0.8)% | Pass |
| T8 | 1.9 (1.4 to 2.3) other banks fail | **Fail** |
| T9 | 1.2 (0.9 to 1.5) other banks fail | Pass |
| T10 | Growth changes by 2.00 (1.74 to 2.25) points | Pass |
| T11 | Output grows -0.11 (-0.18 to -0.05)% a year | Pass |
| T12 | Purchases 0.65 (0.62 to 0.68), investment 4.17 (4.02 to 4.31) times output. Unemployment 4.6 (4.3 to 4.8)%. Late loans 0.67% | Pass |
| T13 | All finite | Pass |
| T14 | 91 of 100 stable. Highest unemployment in the worst worlds: 53%, 37%, 28%, 24%, 24%, 23% | **Fail** |
| R7 | Momentum 0.15 (0.11 to 0.19) | **Fail** |

**The slumps that did not end.** Nine of the 100 long worlds passed 20% unemployment. We ran those nine for 20 more years (`run_stage5_followup.py`; not a planned test). Five recovered. **Four kept sinking, to between 81% and 98% unemployment.** The T14 figures for the worst worlds therefore understate the problem, because the test stopped while they were still falling. **Corrected on 28 December: weak spending was not the cause. See the slump repair below.** The interest rate was at or near zero when the slumps deepened. Worlds with a single bank show similar slumps, so several banks are not their only cause.

**How one large bank failure spreads.** The largest bank loses its capital and a tenth of its assets. 40 pairs each.

| Setting | Other banks that fail | Output over two years | Output over five years | Rescue cost, % of a year's income |
|---|---|---|---|---|
| Standard | 2.8 (2.3 to 3.3) | -3.0 (-3.6 to -2.4)% | -4.3 (-5.1 to -3.6)% | 18 (17 to 20) |
| State never steps in for other banks | 6.0 (5.6 to 6.5) | -3.9 (-4.4 to -3.5)% | -6.3 (-7.1 to -5.5)% | 27 (25 to 29) |
| State always covers other banks | 0.0 (0.0 to 0.0) | -1.3 (-1.8 to -0.8)% | -2.1 (-2.7 to -1.5)% | 14 (13 to 16) |
| No two-way loans (one-way loans remain) | 1.9 (1.4 to 2.3) | -2.5 (-3.0 to -2.1)% | -3.7 (-4.4 to -3.1)% | 18 (17 to 20) |
| 1 link per bank | 2.4 (2.0 to 2.8) | -3.0 (-3.5 to -2.5)% | -4.3 (-5.0 to -3.6)% | 19 (18 to 21) |
| 2 links | 2.6 (2.1 to 3.1) | -2.2 (-2.8 to -1.6)% | -3.9 (-4.7 to -3.1)% | 19 (17 to 21) |
| 5 links | 2.5 (2.1 to 3.0) | -2.7 (-3.3 to -2.1)% | -4.7 (-5.5 to -4.0)% | 20 (18 to 23) |
| 7 links | 2.6 (2.2 to 3.1) | -3.4 (-4.0 to -2.8)% | -4.9 (-5.8 to -4.1)% | 19 (18 to 20) |
| Twice the bank capital | 1.2 (0.9 to 1.5) | -3.2 (-3.6 to -2.8)% | -5.4 (-5.9 to -4.9)% | 16 (14 to 19) |
| Twice the two-way loans | 2.8 (2.2 to 3.3) | -3.0 (-3.5 to -2.5)% | -4.5 (-5.2 to -3.8)% | 19 (17 to 21) |

- T8 failed by a hair: the two intervals overlap by about 0.01 banks.
- The number of links made no clear difference, so the source's finding that contagion peaks at a middle number of links is **not reproduced** with 8 banks.
- With twice the capital, fewer banks fail but output falls as much, because the shocked bank loses more in this test.

**What changes growth and crises.** 24 worlds each, 30 years.

| Setting | Productivity growth a year | Crises per 100 years | Unemployment | Stable worlds |
|---|---|---|---|---|
| Base | 1.31 (1.15 to 1.46)% | 1.4 | 4.5 (4.1 to 5.0)% | 22 of 24 |
| One bank | 1.56 (1.39 to 1.73)% | none possible | 4.9 (4.6 to 5.3)% | 23 of 24 |
| State covers other banks | 1.40 (1.25 to 1.54)% | 0.7 | 4.1 (3.7 to 4.4)% | 24 of 24 |
| No state backstop | 1.35 (1.17 to 1.53)% | 1.2 | 4.6 (4.1 to 5.1)% | 22 of 24 |
| Twice the bank capital | 1.48 (1.33 to 1.63)% | 0.0 | 4.9 (4.7 to 5.1)% | 23 of 24 |
| A quarter less bank capital | 1.46 (1.32 to 1.60)% | 4.6 | 6.3 (5.5 to 7.1)% | 20 of 24 |
| No research | 0.00 (0.00 to 0.00)% | 1.7 | 3.1 (2.6 to 3.5)% | 23 of 24 |
| Twice the research | 3.30 (3.09 to 3.51)% | 1.4 | 5.4 (5.1 to 5.8)% | 24 of 24 |
| Half the research | 0.62 (0.56 to 0.68)% | 2.9 | 4.5 (3.9 to 5.1)% | 23 of 24 |
| No copying | 0.64 (0.59 to 0.70)% | 0.8 | 3.5 (3.2 to 3.8)% | 24 of 24 |

- Faster growth raises unemployment: 5.4% with twice the research, against 4.5% as standard and 3.1% with none.
- In 100 long worlds there were 0.73 (0.55 to 0.92) crises per 100 years, and output was -3.7 (-4.5 to -2.9)% lower in the two years after.
- Banks with a quarter less capital had about three times as many crises. The crisis rate therefore depends on an uncalibrated setting.

**Extreme shocks.** Every series stayed finite. If every bank loses its capital at once, unemployment peaks at 19% on average and is back to 6% ten years later. If half of all deposits vanish, it peaks at 55%. If ideas come ten times as often, it stays at 16%.

**Safe settings.** 40 cases, one setting changed at a time, 4 worlds of 30 years each. 35 had 4 of 4 stable. The others: `partners=1.0` 3 of 4, `closing_cost=0.2` 1 of 4, `to_new=0.25` 3 of 4, `payback=18.0` 3 of 4, `capital_glide=120.0` 3 of 4. A closing cost of 20% of a bank's assets is outside the safe range.

| Seed | Highest unemployment in the test | With 20 more years | In the last month |
|---|---|---|---|
| 83016 | 23% | 23% | 6% |
| 83020 | 21% | 21% | 12% |
| 83025 | 28% | 85% | 81% |
| 83028 | 24% | 24% | 1% |
| 83050 | 37% | 99% | 98% |
| 83056 | 53% | 89% | 89% |
| 83075 | 21% | 91% | 89% |
| 83078 | 23% | 23% | 4% |
| 83090 | 20% | 20% | 11% |

The table above follows the nine slumped worlds.

**Stage 4 rechecked** after the lease correction, with the same seeds: 97 of 100 long worlds stable (before: 97), purchases 0.91 (0.89 to 0.93) times output (before: 0.90 (0.88 to 0.92)), late loans 0.89% (before: 0.89%). Data: `results_stage4_recheck.json`. The other stage 4 tests were not repeated.

This was the second version put through the final tests.

## Slump repair, third version: test plan, fixed 28 December 2026 before the final runs

Asked for by the owner after stage 5: some worlds sank into slumps that never ended.

**The cause was not weak spending.** The earlier explanation in this report, that nothing lifted spending at a zero interest rate, was wrong.
1. A shop orders machines from how fully its machines are used. A shop with fewer than six workers could never pass the point where it orders enough for one more worker, even when it was sold out. About 80 of 100 shops were stuck this way.
2. Sold-out shops have no reason to cut prices when costs fall, and they stop looking for staff, so pay lags. Price over cost rose from about 1.3 to between 1.9 and 3.7 in 95 years.
3. The growing profits are paid to households in proportion to their money. Above a certain profit share, the richest household gains faster than it spends. It also shops at only seven places, which run out. In the collapsed worlds one household of 1,000 ended with 85% to 97% of all deposits.
4. The other 999 could buy less and less, while up to 80% of planned purchases, mostly the rich household's, went unfilled.

Restricted exchange is also what makes wealth pile up in Bouchaud and Mézard (2000) [BOUMEZ00].

**The repair.** A sold-out shop with no free work place now orders machines for one more worker, `plan_one_more`. This is ADAPTED from [DOSI10], where firms expand when planned output exceeds what they can make. It adds no new number.

**Seen in trials, before these marks were set.** Trial seeds: 96000 to 98203.
- 150 years, 16 pairs of worlds: with the rule, nobody held more than a few percent of the money, price over cost ended at 1.34, and 11 of 16 worlds never passed 20% unemployment. The other five peaked at 21% to 25% and recovered; in the four we looked at, unemployment was below 10% again 6 to 27 months after the peak. Without the rule only 4 of 16 were stable, and the worst reached 92%.
- 85 years: 20 of 24 worlds stayed below 20%. **So a miss on T14 is expected.** The mark stays as it was.
- Three other remedies were tried alone: rich households using more shops, dividing estates between heirs, and state payments in slumps. Each only delayed the collapse in some worlds. They are not used.
- State payments of 5% or 10% of average pay to every household, once the interest rate is at zero, were added to the repair on the same 24 worlds: 21 and 22 of 24 instead of 20. That is within luck. The remaining recessions come from falling machine orders, while household purchases drop only about 5%. The payments are off, and are compared again below.

New seeds: 84000 to 86039. Marks T1 to T14 and R7 are unchanged. New marks:

| Test | What is measured | Pass mark |
|---|---|---|
| U1 | 40 worlds of 150 years | In no world does unemployment stay above 15% for more than five years, or average above 15% in the last year. The limit is our choice |
| U2 | Same worlds, money of the richest household at the end | Below 5% of all deposits on average, and below 10% in every world. Our choice |
| U3 | Same worlds, price over cost | Rises by less than 0.25 on average between the first and last five years. Our choice |
| U4 | The same 40 worlds without the rule | The average longest spell above 15% is longer, 95% intervals apart |

**Gate for the next stage:** T1, T4, T6, T10, T13, T14 as before, plus U1 and U2.

## Slump repair, third version: results, 28 December 2026. Gate missed on T14, U1

15 of 19 marks passed. Data: `results_slump_fix.json`. Brackets show 95% intervals.

| Test | Result | Verdict |
|---|---|---|
| T1 | 8 of 8 worlds identical to stage 4. Accounting errors in all runs: 0 | Pass |
| T2 | 1.50 (1.40 to 1.61)% a year | Pass |
| T3 | Real pay grew 0.24 points a year less than productivity | Pass |
| T4 | 2.38 (1.75 to 3.06) crises per 100 years | Pass |
| T5 | -2.5 (-3.6 to -1.4)%, 30 crises | Pass |
| T6 | 2.3 (1.8 to 2.8) other banks fail. Output -2.5 (-3.1 to -1.9)% over two years, -3.7 (-4.4 to -3.0)% over five | Pass |
| T7 | 0.0 (0.0 to 0.0) other banks fail. Output -1.2 (-1.7 to -0.8)% | Pass |
| T8 | 1.5 (1.1 to 1.9) other banks fail | **Fail** |
| T9 | 0.9 (0.6 to 1.3) other banks fail | Pass |
| T10 | Growth changes by 1.55 (1.25 to 1.84) points | Pass |
| T11 | Output grows -0.06 (-0.12 to 0.01)% a year | Pass |
| T12 | Purchases 0.62 (0.58 to 0.65), investment 4.21 (4.01 to 4.40) times output. Unemployment 4.6 (4.4 to 4.9)%. Late loans 0.51% | Pass |
| T13 | All finite | Pass |
| T14 | 89 of 100 stable. Highest unemployment in the worst worlds: 26%, 25%, 23%, 22%, 22%, 22% | **Fail** |
| R7 | Momentum 0.23 (0.18 to 0.29) | **Fail** |
| U1 | 1 of 40 worlds. Longest spell in any world: 43 months. 22 of 40 never passed 20%, worst peaks 28%, 27%, 25%, 25%, 25%, 25% | **Fail** |
| U2 | 0.9 (0.7 to 1.1)% on average, 2.5% at most. Without the rule 55 (42 to 67)% | Pass |
| U3 | Rises by 0.10. Without the rule 1.77 | Pass |
| U4 | 14 (11 to 17) months with the rule, 225 (154 to 296) without | Pass |

**Without the rule, 150 years:** 13 of 40 stable, worst peaks 100%, 98%, 98%, 98%, 98%, 98%. 26 of 40 were above 15% in the last year; with the rule 1.

**The recessions that remain.** In the 100 worlds of 85 years, 11 passed 20%. Their longest spell above 15% lasted 6 to 38 months. Machine orders fall, interest rates reach zero, and hiring recovers once shops need machines again.

| Setting | Productivity growth a year | Crises per 100 years | Unemployment | Highest unemployment | Stable worlds |
|---|---|---|---|---|---|
| Base | 1.44 (1.30 to 1.58)% | 1.8 | 4.5 (4.2 to 4.8)% | 14.7 (13.7 to 15.7)% | 24 of 24 |
| Without the expansion rule | 1.45 (1.35 to 1.55)% | 1.7 | 4.6 (4.1 to 5.2)% | 13.7 (12.6 to 14.7)% | 23 of 24 |
| Support in slumps | 1.48 (1.37 to 1.58)% | 2.2 | 4.3 (4.1 to 4.5)% | 14.4 (13.5 to 15.3)% | 24 of 24 |
| One bank | 1.50 (1.38 to 1.63)% | none possible | 5.0 (4.7 to 5.3)% | 13.8 (12.9 to 14.7)% | 24 of 24 |
| State covers other banks | 1.32 (1.18 to 1.46)% | 0.3 | 4.0 (3.8 to 4.2)% | 13.3 (12.3 to 14.4)% | 24 of 24 |
| No state backstop | 1.44 (1.30 to 1.59)% | 2.1 | 4.7 (4.4 to 5.0)% | 14.2 (13.3 to 15.1)% | 24 of 24 |
| Twice the bank capital | 1.45 (1.33 to 1.57)% | 0.0 | 4.9 (4.7 to 5.1)% | 13.6 (12.7 to 14.5)% | 24 of 24 |
| A quarter less bank capital | 1.49 (1.36 to 1.61)% | 7.5 | 6.3 (5.7 to 6.8)% | 16.2 (15.2 to 17.2)% | 22 of 24 |
| No research | 0.00 (0.00 to 0.00)% | 1.1 | 2.9 (2.6 to 3.1)% | 11.3 (9.7 to 12.9)% | 22 of 24 |
| Twice the research | 2.98 (2.75 to 3.21)% | 2.6 | 5.4 (5.1 to 5.7)% | 15.2 (14.2 to 16.3)% | 23 of 24 |
| Half the research | 0.65 (0.56 to 0.73)% | 3.1 | 4.4 (4.0 to 4.8)% | 14.8 (13.6 to 16.0)% | 22 of 24 |
| No copying | 0.63 (0.58 to 0.68)% | 1.7 | 4.1 (3.9 to 4.3)% | 14.3 (13.4 to 15.2)% | 24 of 24 |

24 worlds each, 30 years. State payments changed unemployment by -0.24 (-0.45 to -0.03) points.

| Largest bank fails | Other banks that fail | Output over two years | Rescue cost, % of a year's income |
|---|---|---|---|
| Base | 2.3 (1.8 to 2.8) | -2.5 (-3.1 to -1.9)% | 20 (19 to 22) |
| No state backstop | 5.8 (5.1 to 6.4) | -3.4 (-3.9 to -2.9)% | 30 (26 to 34) |
| State covers other banks | 0.0 (0.0 to 0.0) | -1.2 (-1.7 to -0.8)% | 15 (14 to 16) |
| No loans between banks | 1.5 (1.1 to 1.9) | -1.9 (-2.4 to -1.5)% | 18 (16 to 20) |
| Twice the bank capital | 0.9 (0.6 to 1.3) | -3.0 (-3.5 to -2.5)% | 17 (14 to 19) |

**Safe settings.** 40 cases, 4 worlds of 30 years. 39 had 4 of 4 stable. Others: `closing_cost=0.2` 3 of 4.

**Extreme shocks**, average of 4 worlds: no shock: unemployment peak 12%, last year 5%; every bank loses its capital: unemployment peak 18%, last year 8%; policy rate 20%: unemployment peak 15%, last year 3%; half of deposits gone: unemployment peak 58%, last year 2%; no bank capital target: unemployment peak 22%, last year 16%; ideas ten times as often: unemployment peak 16%, last year 12%; all best machines lost: unemployment peak 19%, last year 2%.

**Followed further (not a planned test).** The one world that missed U1 (86038) was in a recession when the test ended, with 16% unemployment. We ran it and six others that ended with raised unemployment for 15 more years. All seven came back below 10% within 31 months of the test's end. So no world was found that stays down, but U1 stays a miss.

This was the third version put through the final tests.

## Stage 6: you as the player

Pass marks written on 28 December 2026, before the final run. Final worlds use seeds 87000 to 87699, never used before. The settings were chosen on practice worlds 95001 to 95411 and are now fixed.

### Known from practice, before the final run

- **A real bill could cost a virtual home.** The first version excused missed loan payments for 12 months after a bill. A very large bill took longer to clear, and the bank then took 8 to 16 homes. Now a payment that real bills made impossible is put off without interest and joins the money owed. The limit is the cash the player would have had without any real bill, so the virtual result is exactly the same with and without the bill.
- **Shares of companies that replaced a failed one always rose**, by more than 100% within a few months. Investors still valued them on the losses of the old company. They can now be bought only after a year of their own accounts. The index of stages 3 to 5 includes this rise, so it overstates the market's return. Stage 6 uses its own index of listed companies.
- **The cheapest shares beat the market in every practice world**, by about 9 points a year. Investors expected high profits to fade too fast and did not see that loss-making companies fail more often. The stage 3 test missed this because its index was too high. Investors now learn from 15 years of accounts which profits last and who fails. It took twelve versions, all on practice worlds, to reach a fair market without making recent winners or recent losers a sure win instead.
- An equal split of all shares still beat the market index in most practice worlds, by about 4 points a year, because the largest companies tend to shrink. The equal split is the approved standard to beat, so other rules are compared with it.
- In practice worlds the change to investors left the wider economy as it was.

### Marks

| ID | Question | Mark |
|---|---|---|
| Y1 | A player who only receives real money changes nothing | 8 of 8 worlds identical to the same world without a player, every series |
| Y2 | Accounts | 40 worlds, 240 months of random actions, bills, corrections and scenarios. No error, every ledger balanced |
| Y3 | A real bill never touches the score | 20 worlds, one bill of RM5,000,000, players with shares, homes, a business and home loans. Score and assets identical in all 80 pairs |
| Y4 | One-way link | Unit tests: events count once, corrections and refunds are right, pending events wait, nothing is written back |
| Y5 | No sure win with shares | No other share rule beats the yearly equal split in more than 80% of 48 worlds over ten years |
| Y6 | No large easy gain | No other share rule is ahead of the equal split by more than 4.4 points a year on average, the limit used in stage 3 |
| Y7 | Decisions in a business matter | Selling below cost, and paying 20% more, each leave the owner worse off than automatic decisions, 95% interval below zero |
| Y8 | Business is risky | The owner loses money over ten years in 10% to 60% of worlds with automatic decisions |
| Y9 | Borrowing adds risk | Net worth of landlords with loans varies more between worlds than without |
| Y10 | Scenarios act through causes | 40 worlds. Dearer money lowers investment, a supply loss raises prices and lowers output, a bank loss lowers output, wary investors lower share prices, money handed out raises prices, faster ideas raise productivity. Every 95% interval on the right side of zero |
| Y11 | A normal player does not move the economy | RM100,000 in shares moves share prices by less than 1% on average, and 95% intervals for output and unemployment over five years include zero |
| Y12 | The share market stays realistic | 40 worlds. Fat tails and turbulence that fades in at least 90% of worlds, no link between one day and the next in at least 90%, prices within half to double the value at least 90% of the time |
| Y13 | Long stability, the mark missed three times before | At least 95 of 100 worlds of 85 years stable |
| Y14 | An active player does not upset the economy | 40 of those worlds with an active player: at most 2 fewer stable than without |

**Gate for stage 7:** Y1 to Y6 and Y14. Y13 is reported, because chumo accepted the miss before this stage.

### First version: Y14 failed (28 December 2026)

Worlds 87000 to 87699. Every short test passed. Y13 was missed (86 of 100 stable). **Y14 failed badly: only 1 of 40 worlds stayed stable with an active player, against 33 of the same 40 without.** Unemployment peaked between 76% and 89%. The player owned about 412 of 950 homes after 85 years.

**Cause:** rent and dividends left the economy for the player's account and hardly any came back, so other households had less and less to spend. Owning half of all homes made this much worse.

**Two changes, chosen on practice worlds 95501 to 95512:**

1. Money the player takes out returns to circulation over 12 months, paid equally to all households. Money the player puts in is taken back at the same speed, in proportion to deposits (ADAPTED). It stands for a state that borrows idle savings and spends them.
2. One player can own at most 1% of all homes, about 10 here (GAMEPLAY). With money returning alone, two practice worlds improved but one still reached 38% unemployment. With a limit of 5% as well, 5 of 8 worlds were stable; at 1%, 10 of 12.

**Second final run.** The marks stay the same. Everything that a player's money can change is run again on new worlds, 88000 to 88699: Y1 to Y3, Y5 to Y9, Y11 and Y14. Y10, Y12 and Y13 keep their first results, because the changes do nothing in worlds without an active player. Two of the 100 long worlds were run again with the new code and were identical.

### Results, second version

Code: `run_stage6.py`. Results: `results_stage6.json`, and `results_stage6_first.json` for the first version. Two unit tests were added for the two changes.

| ID | Result | Passed |
|---|---|---|
| Y1 | 8 of 8 worlds identical | Yes |
| Y2 | 40 of 40 worlds, no error, 105,684 entries and 220 scenarios, every ledger balanced | Yes |
| Y3 | 80 of 80 pairs identical, score and assets | Yes |
| Y4 | All unit tests pass | Yes |
| Y5 | Best rival, monthly equal split or cheapest shares, beats the yearly equal split in 37.5% of 48 worlds | Yes |
| Y6 | No rule is ahead of the equal split on average. The closest is 0.6 points a year behind | Yes |
| Y7 | Against automatic decisions, below cost −19.1 points a year (−21.8 to −16.4), 20% more pay −10.6 (−14.2 to −6.9) | Yes |
| Y8 | The owner loses money over ten years in 31% of worlds and loses control in 27% | Yes |
| Y9 | Spread of net worth growth 3.7 points with loans, 2.2 without. Borrowers lost 0.1 homes on average | Yes |
| Y10 | All six directions right, first run | Yes |
| Y11 | RM100,000 moves share prices by 0.57%. Output +0.19% (−0.41 to 0.79), unemployment −0.06 points (−0.62 to 0.50) | Yes |
| Y12 | All four in 100% of worlds, first run | Yes |
| Y13 | 86 of 100 stable, highest unemployment 24%, none above 15% in the final year, first run | **No**, fourth miss |
| Y14 | 35 of 40 worlds stable with an active player, 34 of the same 40 without. Highest unemployment 26% with, 31% without | Yes |

**13 of 14 marks met. The gate for stage 7 is met.** This was the second version put through the final tests. The active player ended with 10 homes. The 40 worlds without a player include one that reached 31% unemployment, higher than any of the 100 worlds of Y13.

**Yearly returns before inflation, 48 worlds of ten years, simulated**

| Choice | Score | Net worth growth | Worlds where the owner lost money |
|---|---|---|---|
| Whole market | 10.5% | 9.7% | 0% |
| Equal split, yearly | 13.6% | 12.8% | 0% |
| Cheapest on earnings | 13.1% | 10.3% | 0% |
| Recent winners | 11.1% | 10.7% | 2% |
| Recent losers | 0.8% | −0.1% | 42% |
| One middle company | −8.8%, pulled down by total losses | 1.3% | 40% |
| Homes to let | 3.9% | 3.3% | 6% |
| Homes to let, with loans | 3.5% | 2.4% | 31% |
| Business, automatic | −7.7%, pulled down by total losses | 3.0% | 31% |
| Business, price 60% over cost | 8.2% | 8.6% | 8% |

These are results of an artificial economy. They say nothing about real shares, homes or businesses.

**Side effect of the second version.** Buying a very large amount of homes with cash now lowers output: about 0.7% for RM775,000 and 3.0% for RM2.2 million, over five years. In the first version the second figure was 0.7%, for more homes. The likely cause is that money put in is taken back from everyone's deposits within months, while sellers hold on to what they were paid. Y11 only tests shares, so no mark caught this.

## Shop prices in the game: customers now compare (28 December 2026)

**Fault.** A shop run by the player gained from very high prices. Customers picked one of the seven shops they know at random, so a price three times cost lost only part of its sales.

**Evidence.** Hottman, Redding and Weinstein (2016, HOTTMAN16) model demand with a constant elasticity of substitution and report an average of 3.65 between firms for 12 product groups. DellaVigna and Gentzkow (2019, DELLAV19) find most US food store price elasticities between −1.5 and −3.

**Tried first, on trial worlds 97101 to 97112.** Every customer of every shop weighing prices, at strength 3.65 and 2.25. It removed the fault but unsettled the economy: 1 of 6 long worlds stayed below 20% unemployment at 3.65, and 5 of 8 at 2.25, against 7 of 8 without it. Rejected.

**Chosen.** Customers weigh prices only when one of the shops they know is run by the player (PLY-05). The other shops price by a rule near cost. Trial worlds 97201 to 97212: over three years, the middle profit at 60% above cost fell from 2.2 times the automatic shop's to half of it.

**Marks, written before the final run.** Worlds 89000 to 89039 for P1 to P3, ten years each, control bought in the middle company.

| Test | Pass mark |
|---|---|
| P1 | Prices 60% above cost, and three times cost, do not beat automatic decisions on average |
| P2 | Below cost, and 20% more pay, are each worse than automatic, 95% interval below zero |
| P3 | With automatic decisions the owner loses money over ten years in 10% to 60% of worlds |
| P4 | The 40 worlds of Y14 (88600 to 88639) played again: at most 2 fewer stable with the player than the 34 without |
| P5 | A world without a shop run by the player is identical to the version before the change |

**Results, first and only final run.** Raw figures: `research_prototype/results_shop_prices.json`.

| Test | Result | Met |
|---|---|---|
| P1 | Against automatic, 60% above cost −10.6 points a year (−26.3 to 5.1), three times cost −46.3 (−57.1 to −35.5) | Yes |
| P2 | Below cost −46.3 (−57.1 to −35.5), 20% more pay −25.6 (−39.2 to −12.0) | Yes |
| P3 | The owner loses money over ten years in 42% of 40 worlds | Yes |
| P4 | 31 of 40 worlds stable with the player, 34 without. At most 2 fewer allowed | **No**, by one world |
| P5 | One world with shares and no shop, ten years: identical to the last digit | Yes |

**Reading P4.** Eight worlds lost their stable mark with the player and five gained it, so part of the difference is luck. The highest unemployment was 28% with the player and 31% without, and none was above 18% at the end. The rule was not changed after this. Prices 20% above cost were not clearly better than automatic (4.5 points, −8.1 to 17.0).
