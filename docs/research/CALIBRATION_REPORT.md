# Calibration report

**No model has been calibrated.** This page holds the plan and the published values we will compare our estimates with. None of the values may be used in the engine as they stand.

## Published reference values

| Quantity | Value | Setting | Source | Caution |
|---|---|---|---|---|
| KLCI daily GJR-GARCH | ω 0.0086, α 0.0733, γ 0.0656, β 0.8914 | 1990 to Oct 2026 | VLAB | Units appear to be percent squared. Persistence 0.9975 implies about 29% long-run annual volatility by our calculation |
| KLCI weekly GARCH, Student-t | α 0.0972, β 0.8958 | 2000 to 2018 | JEFRIE20 | Weekly, cannot be compared directly with daily |
| US monthly volatility, two regimes | 4.89% and 2.45% | 1953 to 2010 | ANGTIM11 | Regime means not significantly different |
| Real equity return and volatility | 6.88%, 21.79% a year | 16 advanced economies, 1870 to 2015 | JORDA19 | Excludes Malaysia |
| Real bill return | 1.03% a year | Same | JORDA19 | Same |
| Policy rule for Malaysia | smoothing 0.931, inflation 1.284, output 0.118 | 2005 to 2021 | MCNELIS23 | The output term uses growth, not the output gap |
| Inflation response to output gap | about 0.4 | Malaysia, 2002 to 2016 | IMF18147 | Conflicts with WILLIAMS26 |
| Spending from extra income | 0.81 down to 0.25 | Malaysia, 2009/10 | MURUG13 | Cross-section, old |
| House price momentum and correction | 0.33 and 0.25 | 62 US cities, 1979 to 1995 | CAPOZZA04 | Gives a damped cycle of about 18 years by our calculation. Not Malaysian |

## Approach for the virtual economy
Parameters start from published models and are labelled `UNCALIBRATED`. For each one, record the source value, the chosen value, the reason and a tested range. Public statistics may later narrow the ranges.

## Earlier plan for stocks and portfolios (parked: needs price data)
1. Obtain licensed daily total returns for the KLCI and its shares, including delisted ones.
2. Split the data by date: fit, tune, and a final test period that is opened once.
3. Fit FIN-01 on three windows: all data, from 2000, and the last 10 years. Report differences.
4. Report standard errors, and carry parameter uncertainty into simulations by drawing parameters as well as shocks.
5. Set the equity premium as a range, with low, middle and high cases shown to the player.
6. Record data checksum, code version, seed and date for every fitted value.
