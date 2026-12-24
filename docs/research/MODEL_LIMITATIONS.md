# Model limitations

## The engine as a whole
- It illustrates how markets and economies can behave. It does not forecast Malaysian markets or recommend investments.
- Passing tests on past data does not guarantee realistic behaviour in new conditions.
- Combining separately tested models creates a new model. The combination needs its own validation.
- Much of the evidence is from the United States and Europe. Transfer to Malaysia is an assumption until tested.

- The virtual economy follows published rules, but its parameter values are hypothetical until calibrated. It shows how things can work, not how Malaysia works.
- Agent-based economies can collapse after small parameter changes, and different rules can give similar results.

## Stocks and portfolios
| Model | Main limitation | What the player is told |
|---|---|---|
| FIN-01 | Does not explain why shocks happen; long-run volatility depends on the sample | "Simulated market. Not a forecast." |
| FIN-02 | May understate how strongly shares fall together | Diversification reduces company risk, not market risk |
| FIN-03 | Price impact unsupported for Bursa shares | Large orders are capped |
| PRT-02 | Cannot exceed the worst blocks of history | Worse outcomes than shown are possible |
| PRT-03 | Tail estimates are noisy | Shown with an interval |
| PRT-04 | Optimised weights are unreliable | Compared with an equal split every time |
| PRT-05 | Small input changes move the value a lot | Shown as a range |

## Found by the prototype
- **Long-term ranges assume a stable average return.** Version 0.2.0 corrected ranges that were too narrow. In simulated worlds they now hold 88% to 94% of outcomes instead of 90%. If the true average drifts over decades, they will be too narrow again. The game should say "about 90%".
- **Volatility memory fades.** The size of daily moves was barely related after 100 days (0.01). Real markets usually show longer memory, so test V3 may fail.
- **The market model breaks down in extreme starts.** At ten times normal daily volatility it produced returns below −100%, and the safety limit stopped the run.

## Found by stage 1 of the virtual economy
- **Partial match with its source.** Four of seven published results were not matched: unmet demand, how often prices change, firm-size inequality, and the size of unemployment when wage demands never fall. The paper's text leaves some rules open.
- **A pay-cut spiral.** If firms cut pay after less than about 18 fully staffed months, wages, demand and jobs can fall together without recovery.
- **No rescue from a sudden loss of money.** Prices fall too slowly, so mass unemployment follows. A central bank and government arrive in stage 2.
- **Too calm.** No booms, busts or failures yet.

## Found by stage 2, after the repair
- **The gate is still missed.** Household spending swings more than output in about one world in six.
- **Interest rates barely matter for output.** Do not teach from this version that a rate rise cools the economy or that a central bank steadies it.
- **Failures rise only slightly in downturns.** They depend mostly on debt and on each shop's own luck with productivity.
- **It cannot recover from the largest shocks**, such as output per worker halving.
- **Inflation runs below the 2% target**, at about 0.4%.
- **Several values are our choices**, tuned on trial worlds: starting public debt, how slowly taxes adjust, how fast machine gaps close and how little net worth owners may leave.

## State of the research
- The review is targeted and used web search, so relevant papers may be missing.
- 65 of 83 references were matched to a Crossref or OpenAlex record. The rest are mostly working papers, theses and institutional pages without one.
- 49 were read in text or substantial extract, through an automated page reader. 20 were read as an abstract, record page or reliable description. 14 were only located or are still to be looked up.
- Several Malaysian papers could not be opened.

## Mechanisms marked UNVALIDATED
Price impact on Bursa shares. Property vacancy. Effects of technological breakthroughs. Any link from news or sentiment to prices. Malaysian house price dynamics.
