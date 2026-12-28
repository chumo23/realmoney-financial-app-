# Literature review

**Version 1.0, 24 December 2026.** Sections 1 to 6 were written for the earlier goal and remain useful as benchmarks. Section 7 covers the virtual economy. Each stage still needs a fuller review before it is built. Bracketed codes refer to `references.csv`, which records how closely each source was read. Text was read through an automated page extractor, so equations need a check against the PDF before implementation.

This is a targeted review, not a systematic one. Papers were found by web search, so relevant work may be missing. 63 of 81 references were matched to Crossref or OpenAlex, and OpenAlex flags none of the 42 it could check as retracted. One, [CAIANI16], has a corrigendum that must be read before use.

## 1. Stock prices and returns

**What a credible market must reproduce.** Cont's list of stylised facts [CONT01] is the usual yardstick. A 2023 re-test on Dow 30 intraday data [RATL23] supported eight of the eleven, including no simple predictability, heavy tails, volatility clustering and slow decay of volatility. It did not support gain/loss asymmetry, the leverage effect or asymmetry across timescales. The sample is only 103 trading days, so this weakens those three facts without overturning them.

**Geometric Brownian Motion** has thin tails and constant volatility, so it fails on heavy tails and clustering by construction. It is useful only as a teaching baseline and a benchmark to beat.

**GARCH family.** Hansen and Lunde [HANLUN05] compared 330 models. For exchange rates nothing significantly beat GARCH(1,1). For IBM shares it did less well, and the best model allowed asymmetric responses and t-distributed errors. Glosten and co-authors [GJR93] also found that negative shocks raise next-period variance while positive ones do not.

**Malaysian evidence points the same way.** On weekly data for 2000 to 2018, t-distributed errors fitted best among symmetric models for all four Bursa indices, and an asymmetric threshold model fitted best among asymmetric models for the KLCI [JEFRIE20]. V-Lab's daily KLCI estimates for 1990 to 2026 give a leverage term of 0.0656 with a t-statistic of 2.80 [VLAB].

**A problem we found in the V-Lab numbers.** Their persistence is 0.9975. Combined with their constant, our calculation gives a long-run volatility of about 29% a year. The sample contains the 1997 to 1998 crisis, and estimates this close to 1 make the long-run level very fragile. These values must not be copied into the engine. We propose to anchor long-run volatility to a chosen sample and report how results change with that sample.

**Stochastic volatility (Heston)** [HESTON93] was built for option pricing. Its volatility is hidden, so estimation is harder, and CapitalWorld does not price options. Benefits over GARCH for this use are not established by anything we read.

**Regime switching.** Ang and Timmermann [ANGTIM11] estimate two US regimes with monthly volatility of 4.89% and 2.45%. They cannot reject that both regimes have the same mean return, so labels such as "bull" and "bear" are really high and low volatility. Combining regimes with GARCH is possible [HAAS04] but adds estimation difficulty.

**Agent-based markets.** The best model in Franke and Westerhoff's contest [FRANKE12] generates clustering and heavy tails from switching between fundamental and trend-following traders. It has seven estimated parameters fitted to the S&P 500 for 1980 to 2007. It is valuable for teaching why bubbles form. It has not been fitted to Malaysia in anything we found.

## 2. Crashes and contagion

Merton's jump model [MERTON76] adds rare sudden drops. Later work found strong evidence for jumps in both returns and volatility [ERAKER03]. Bates [BATES19] then showed with intraday data that crashes such as 1987 developed over the day through volatility feeding on itself, and that individual price jumps were small.

**Consequence for the design:** crashes should mainly come from volatility dynamics and heavy tails. Adding a separate jump process on top risks counting the same crash twice.

**Contagion.** Forbes and Rigobon [FORRIG02] showed that correlations rise mechanically when volatility rises. After correction, the 1987, 1994 and 1997 episodes showed virtually no contagion. A factor model whose market volatility changes over time already produces this effect. Correlations that rise more in falls than in gains [ANGCHEN02] remain a separate test the model must face.

## 3. Expected returns

**Timing the market.** Welch and Goyal [WELGOY08] found that no proposed predictor would have helped a real investor beat the historical average out of sample. The engine therefore will not contain a hidden predictable signal for players to discover.

**Level of returns.** Across 16 advanced economies from 1870 to 2015, average real returns were 6.88% for equity, 1.03% for bills and 7.06% for housing [JORDA19]. Malaysia is not in that sample. A Malaysian premium is an open calibration question, not a number we can state today.

**Individual shares.** About 4% of US listed companies account for all net wealth created above Treasury bills since 1926 [BESSEM18]. A simulated market in which most shares do well would teach the wrong lesson.

**Factors.** Fama and French's three factors explain most variation in diversified US portfolios, with R² typically above 0.93 [FF93]. One study supports the three-factor model on Bursa Malaysia for 2005 to 2018 [ROHUMA23]. That is a single paper read in abstract. High R² for portfolios does not carry over to single shares.

## 4. Portfolio choice and risk

**Mean-variance optimisation** is the foundation of portfolio theory but is fragile in practice. DeMiguel and co-authors [DEMIG09] found that none of 14 models consistently beat an equal split across seven datasets. They estimate that about 3,000 months of data would be needed with 25 assets. Shrinking the covariance matrix [LEDWOLF04] reduces estimation error, but nothing we read shows that it reliably overturns that result.

**Risk measures.** VaR gives a threshold and says nothing about losses beyond it. CVaR averages those losses, and Rockafellar and Uryasev [ROCKUR00] show it can be calculated and optimised as a linear programme.

**Long-term projection.** Simulating from resampled blocks of history [POLROM94] keeps the observed shape of returns and short-term dependence. It cannot produce anything worse than the building blocks in the sample. It also treats the historical average as certain. Pástor and Stambaugh [PASSTA12] find that uncertainty about expected returns makes shares substantially more volatile for long-term investors, so our ranges now include it.

**Investor behaviour.** US households that traded most earned about 11% a year against about 18% for the market from 1991 to 1996 [BARODE00]. Transaction costs must be visible in the game.

**Trading costs.** Almgren and co-authors [ALMGREN05] estimate price impact on US large caps. The model explains under 1% of individual outcomes and has little small-cap data. Its use on Bursa shares is unsupported until tested.

## 5. Macroeconomy (survey level)

- **Accounting foundation.** Stock-flow consistent models require every payment to have a source and a destination [NIKZEZ17]. The same survey warns that investment equations are contested and the supply side is often thin.
- **Agent-based foundation.** Caiani and co-authors [CAIANI16] combine agents with full accounting, but unemployment is too volatile (13.25 against 8.22 in the data). Poledna and co-authors [POLEDNA23] report the first agent-based model able to compete with standard forecasting models, for Austria. An open-source version exists [BEFOREIT] and is licensed AGPL-3.0, which can oblige you to publish your source code if you build on it.
- **Interest rates.** For Malaysia, quarterly 2005 to 2021, one estimate gives smoothing of 0.931, inflation response of 1.284 and output response of 0.118 [MCNELIS23]. Taylor's original weights [TAYLOR93] are for the United States.
- **Delays.** US evidence shows output peaking about one and a half years after a monetary shock and inflation about two years after [CEE05].
- **Inflation. The Malaysian evidence conflicts.** An IMF paper finds an output gap effect of roughly 0.4 [IMF18147]. A 2026 Bank Negara paper calls the unemployment relationship weak, with the wrong sign before COVID [WILLIAMS26]. The engine should carry wide uncertainty here.
- **Exchange rates.** Structural models did not beat a random walk out of sample [MEEROG83].

## 6. Households, housing and business (survey level)

- **Spending.** Bank Negara estimates that spending out of an extra ringgit falls from 0.81 for households earning up to RM1,000 a month to 0.25 above RM10,000 [MURUG13]. The data are a 2009/10 cross-section and cannot separate temporary from permanent income.
- **Saving.** Buffer-stock theory [CARROLL97] describes the typical household better than the textbook life-cycle model, according to its author.
- **Risk attitudes.** The well-known prospect theory parameters come from 25 students whose choices were not paid [TVKA92]. The general patterns replicated across 19 countries for 94% of items, often in weaker form [RUGGERI20]. We propose to use the theory for feedback to the player and not to drive prices.
- **House prices** show inertia [CASHIL89]. In 62 US cities, average estimates were 0.33 for momentum and 0.25 for correction toward fundamental value [CAPOZZA04]. We found no comparable Malaysian estimate. One Malaysian study has 25 annual observations and reports no coefficients [ZAINI26].
- **Business.** Demand estimation [BLP95] and distress prediction [ALTMAN17] were located but not read.

## 7. Building an independent virtual economy
**A small economy can produce cycles by itself.** Lengnick's model [LENGNICK13] has 1,000 households and 100 firms with simple rules. Cycles, a link between inflation and unemployment, and skewed firm sizes emerge without outside shocks. It has no banks, failures or growth.

**Credit and machines add deep crises.** Assenza and co-authors [ASSENZA15] add capital goods and lending. In their tests, only the full model produced deep crises. Its investment was too volatile, at 15.3 against 7.5 in the data.

**Growth and competition.** Dosi and co-authors [DOSI10] reproduce a long list of facts about firms and business cycles, but do not model financial markets. Growth in their model comes from research that machine makers pay for. In data, labour productivity grew about 1.6% a year in the United States and the euro area from 1890 to the First World War [BERCETLEC16].

**Stability is not guaranteed.** Gualdi and co-authors [GUALDI15] show that a small change in how fast firms hire and fire can move unemployment from near zero to near total. Near the edge, small events become large ones.

**Share prices from traders.** The Franke and Westerhoff model [FRANKE12] fits US data on heavy tails and turbulence with two kinds of trader. An order book model [CHIARELLA09] gives more detail at a higher cost, and gave larger gains than losses in some settings, the opposite of real markets. Borrowing by investors [THURNER12] is a separate route to crashes: forced sales feed on themselves.

**Linking shares and the economy** can destabilise both [WESTER12]. A study of US counties finds that people spend about 3.2 cents more a year for each extra dollar of share wealth [CHORNEN21]. US consumption reacts to lasting changes in wealth and hardly to passing ones [LETLUD04]. It also reacts slowly: about 71% of a change carries over to the next quarter [CAROTS11]. Swedish households spend 39% to 60% of extra dividends but only about 3% of extra capital gains, except the poorer half, who spend about 23% [DIMAGG20].

**Several shares at once.** Schmitt and Westerhoff [SCHWES14] let traders move between two markets hit by shared shocks, which makes the markets move together. For single US shares, about 16% of the variance comes from the whole market, 12% from the industry and 72% from the company [CLMX01]. News about a company's cash flows matters more than twice as much as changes in what investors demand [VUOLT02].

**Company value and price.** Ohlson [OHLSON95] values a company from its book value and the part of its profit above normal, which fades. Shiller [SHILLER81] found US share prices five to thirteen times more volatile than dividends could justify. Black [BLACK86] judged a market efficient if price stays within a factor of two of value at least 90% of the time.

**Money moving prices.** One study estimates that a dollar put into the whole market adds about five dollars to its value, and about one for a single share [GABKOI21]. Trading costs rise when dealers lose money or hold large positions [COMFOR10].

**Property.** A Bank of England model [BAPTISTA16] with 10,000 households produces booms and busts. They almost vanish when buyers stop projecting past price growth. It has no foreclosures. A later version [CARRO22] publishes its settings. US yearly price changes carry over at about 0.7 and partly reverse over five years, and three-year changes vary by about a fifth of the price [GLAGYO06]. A mortgage rate one point lower goes with prices 1.8% to 13% higher, depending on method and period [GLAGOTGYO13]. UK government estimates say 1% more homes lower prices by about 2% [GLEESON23]. No comparable Malaysian estimate was found.

**Why home loans fail.** Life events such as job loss, illness or divorce are needed for about 94% of US defaults on homes worth less than the loan [GANNOE23]. Defaulters have little cash: a median of about $500, against more than $6,000 for all households in the survey [GERARDI18]. Foreclosed homes sell for about 27% less [CAMGIGPAT11].

**Contagion.** Better-connected banks share small losses, but a rare failure can then spread widely [GAIKAP10]. Studies of real bank networks find that contagion is unlikely but cannot be ruled out, and they rest on strong assumptions [UPPER11].

**How often crises happen and what they cost.** There were 151 systemic banking crises between 1970 and 2017 [LAEVAL20]. In 14 rich countries the yearly chance was 4% after 1971, and output fell 7.9% against its trend [SCHTAY12]. Financial recessions are about twice as deep as normal ones, 3% against 1.5% from peak to trough [JORSCHTAY13]. Closing a bank costs about 10% of its assets, on top of losses on the assets themselves [JAMES91].

**Budget rules in a crisis.** In a model with several banks, rules that force budget cuts in slumps make crises more likely, and escape clauses remove most of the harm to growth [DOSI15].

**How to judge such models.** Matching known patterns is a minimum and does not prove the mechanism is right [FAGIOLO19]. The field's leading survey says that estimating large economic agent-based models "is in its infancy" [AXTFAR25].

## 8. Gaps to close
1. Read the original of [MARKO52]. 2. Read other sources at level `A`, `B` or `U` before relying on them. 3. Malaysian equity premium, small-cap costs and factor returns. 4. Malaysian house price dynamics, vacancy and rent. 5. Full reviews for business, housing and human capital. 6. Liquidity, price discovery and sentiment, which have only been touched on.

## Slumps that do not end (added 28 December 2026)
- **Wealth can condense in very few hands** when exchange is restricted [BOUMEZ00]. Estate and capital income taxes reduce inequality in a model with finite lives [BENBISZHU11].
- **Budget rules that force cuts in a slump** raise unemployment and crises sharply in a related model [DOSI15]. Our taxes already pause in slumps.
- **Public spending at a zero interest rate.** In Japan the first-quarter effect on output was 1.5 for each unit spent, against 0.6 in normal times [MIYAMOTO18]. Over a century of US data there is no clear difference [RAMZUB18]. The evidence is mixed.
- **What the evidence meant here.** The slumps in our economy came from shops that could not expand, not from weak spending, so the repair is in the investment rule. All four sources except [BENBISZHU11] and [DOSI15] were read as abstracts only.

## You as the player (added 28 December 2026)

| Question | What was found | Use |
|---|---|---|
| Do owners of a private business earn more than share investors? | No higher returns than public equity, although their wealth is very concentrated [MOSVIS02] | A business must not be an easy win |
| What does control of a company cost? | 14% on average over 412 sales in 39 countries, from −4% to 65% [DYCZIN04] | Premium for buying control |
| What do homes return? | About 7% a year after inflation in 16 rich countries from 1870 to 2015, close to shares and much steadier. Rent is counted after upkeep [JORDA17] | Benchmark. Upkeep is missing here |
| How should a fair score treat money coming in and out? | Time-weighted return removes it [GIPS20] | The score |
| Do active traders win? | Households that traded most earned less than the market [BARODE00] | Every trade costs money |
| Do profit differences last? | They fade by about 38% a year [FAMFRE00] | How investors value companies |
| Does an equal split beat a market weighted by size? | Yes, with monthly rebalancing and at higher risk [PLYUPP12] | The same appears here, so the equal split stays the standard to beat |

All were read as abstracts or extracts. The research on takeover offers was searched but no usable average premium was found in the source we could open.
