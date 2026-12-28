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

## Found by stage 3, the share market
- **Share prices now matter only a little for the economy.** The first version counted company profits twice and made household purchases swing 1.2 times as much as output. The repaired rule brings this to 0.88, as without the link, and a 30% price fall lowers purchases by about 0.4% over a year. A share crash alone does not cause a recession here.
- **Rare collapses.** Four of 100 long worlds went above 20% unemployment, and one reached 65.5%. The cause was not studied.
- **Turbulence fades too soon.** After 100 days the size of daily moves is linked by about 0.05, against 0.07 to 0.12 in real indices.
- **Shares move together too much.** The market explains about 43% of a share's daily variance, against 16% in US data. Spreading money over many companies therefore reduces risk less than it does in reality.
- **Falls are no more turbulent than rises.** In real markets they usually are.
- **Large falls are frequent.** The index drops by 20% or more about 16 times a century.
- **Chasing trends does not cause crashes here.** Changes of mood and large random orders do. Do not teach the opposite from this version.
- **Knowing the exact company value is an advantage.** Buying the cheapest shares beat the index by about 2.4 points a year, though not in every five-year period. Show the player company accounts, not the investors' value estimate.
- **Households do not choose shares.** They own the market together in proportion to deposits. Companies cannot raise money by selling shares.
- **Several values are our choices**, tuned on trial worlds: the size of shocks to single shares, the dealer's size and how weakness of the dealer affects prices.

## Found by stage 4, homes and mortgages
- **A home price boom does not lift the wider economy, by construction.** Money moves between households, but the rules stop the home market from adding much spending overall, and yearly home price changes show no link with output. Do not teach that a housing boom or crash causes a recession here.
- **Prices react too strongly to supply**, about 5% for each 1% of homes. The UK estimate is about 2%.
- **Unpaid home loans come from a simple rule.** Personal crises strike at random and do not depend on the economy. Their size was chosen so that arrears are near UK levels (0.89% here). Job loss adds little.
- **More landlords do not make prices swing more**, unlike in the source model.
- **Nobody builds homes**, and location does not exist. Rents barely respond to supply.
- **Settings are British or hypothetical.** Malaysian loan rules, stamp duty and property gains tax are missing.
- Household purchases swing 0.90 times as much as output over 85 years, after the repair.
- **A long slump can feed on itself.** In one practice world prices fell while the interest rate was already zero, home prices dropped, debts grew heavier and unemployment reached 84%. Nothing in the model ends such a slump. None of the 100 final long worlds did this: 3 passed the 20% limit, and the worst reached 21%.

## Found by stage 5, several banks and innovation
- **Endless slumps are repaired, deep recessions remain.** Before 28 December some worlds sank to 81% to 98% unemployment and stayed there, because sold-out small shops could not expand and one household ended with most of the money. With the repair no world of 40 that ran 150 years did. But unemployment still passes 20% at times: in 11 of 100 worlds over 85 years and 18 of 40 over 150 years, with a peak of 28%. These recessions end by themselves.
- **Unemployment is a little high**, about 5.2% to 5.4% on average.
- **Stages 2 to 4 on their own still have the old fault.** The repair starts with research in stage 5. Use the full economy for anything longer than about 40 years.
- **Money can still pile up if profits grow faster than pay.** Profits go to households in proportion to their deposits, not to shares they chose to buy. Check the richest household's share after any change to prices, pay or investment.
- **State payments in slumps** lower unemployment by only about 0.2 points here, because these recessions come from falling machine orders. This is not evidence about real support programmes.
- **Bank crises depend on an uncalibrated capital level.** They now come about 2 to 2.5 times per 100 years, close to the 2 to 4 seen in real countries. With a quarter less capital they come 7.5 times.
- **How many links banks have makes no clear difference here**, unlike in the source model.
- **The average pace of growth is an input.** One setting was chosen to land near 2% a year. The model can show what more research does, not how fast a real economy grows.
- **Real pay still lags productivity a little**, by about 0.1 to 0.2 points a year over long periods. Do not teach this as a law of growth.
- **Faster growth brings more unemployment** (2.9% without research, 4.5% as standard, 5.4% with twice the research). This comes from slow hiring rules and is not a finding about technology.
- No bank runs, no fire sales, no loans to share investors, and no foreign banks.
- Home price momentum changes with the length of the test: 0.23 over 40 years, 0.18 over 85 and 0.15 over 150. The mark is 0.2 or more.

## Found by stage 6, you as the player
- **The market index of stages 3 to 5 was too high.** It counted the jump in shares of companies that had just replaced a failed one, which nobody could have bought fairly. Stage 6 uses an index of listed companies only. Results of those stages that compare strategies with the index are not reliable.
- **How investors value companies changed.** They now learn from company records. The learning rule is our own and UNVALIDATED. It reached its form after twelve versions on practice worlds.
- **An equal split beats the market weighted by size** by about 3 points a year here, in about 80% of worlds. Real studies also find such a gap, but we have not compared the size. Do not present it as advice.
- **Single shares have more extreme days than real ones**, and the market now explains less of each share's movement. See Y12.
- **A total loss sets the score to zero for good**, because monthly returns are multiplied. Show the score by year as well.
- **Homes to let earn about 4% to 4.6% a year here, before inflation, well below shares.** In 16 rich countries homes earned about as much as shares. The model also leaves out upkeep and tax, which would lower the return further. Do not teach that shares beat property from this version.
- **Shop prices, repaired 28 December 2026 (PLY-05).** Prices 60% over cost used to beat automatic decisions by about 5.6 points a year. Customers now compare the price of a shop you run, and such prices no longer win. Only shops run by the player are compared in this way, because comparing every shop unsettled the economy.
- **A player with a shop may make long worlds slightly less steady.** 31 of 40 worlds stayed stable over 85 years, against 34 without a player. The mark allowed 2 fewer. Part of this is luck.
- **Home loans almost never fail for the player**, because a payment that real bills made impossible is put off for free. This protects real spending but softens the lesson about debt. Show the money owed clearly.
- **A very rich player disturbs the economy.** Buying RM2.2 million of homes with cash lowers output by about 3% over five years. The rule that returns the player's money to circulation is our own, and its speed is hypothetical.
- **One player can own only about 10 homes.** This is a game rule that keeps the economy stable, not a finding about property.
- **A supply loss lowers unemployment a little**, because shops need more workers to make the same goods. Real supply shocks often do the opposite. Do not teach this.
- **Scenario sizes are hypothetical.** Only their direction was tested.
- Idle virtual cash earns no interest. There are no taxes, funds or pensions for the player.
- The link to the real finance app is not connected. Only invented events were used.

## State of the research
- The review is targeted and used web search, so relevant papers may be missing.
- 92 of 124 references were matched to a Crossref or OpenAlex record. The rest are mostly working papers, theses and institutional pages without one.
- 71 were read in text or substantial extract, through an automated page reader. 38 were read as an abstract or record page. 15 were read only through another source, only located, or are still to be looked up.
- Several Malaysian papers could not be opened.

## Mechanisms marked UNVALIDATED
Price impact on Bursa shares. Property vacancy. Effects of technological breakthroughs. Any link from news or sentiment to prices. Malaysian house price dynamics.
