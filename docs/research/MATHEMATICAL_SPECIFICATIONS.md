# Mathematical model specifications

**Version 0.3, 24 December 2026. Approved for a research prototype on simulated data.** The prototype is in `research_prototype/`. **Under the revised objective, FIN-01 becomes a benchmark and FIN-02 a measuring tool, if approved.** Their equations do not change. Eight specifications cover the stocks and portfolios build. The ECO, MKT and HOU models in the registry each get a full specification at the start of their stage.

Bracketed codes refer to `references.csv`. Labels such as `PUBLISHED` and `ADAPTED` are defined in `RESEARCH_POLICY.md`. Where a source's equations were garbled in extraction, the form shown is the standard one and must be checked against the PDF before coding. No parameter below is a calibrated value.

## FIN-01: Market index: GJR-GARCH(1,1) with Student-t shocks

**Simulation purpose.** Generate daily market returns with realistic volatility in Synthetic Scenario Mode. Never used in Real Market Mode.

**Original research.** Glosten, Jagannathan and Runkle (1993) for asymmetric variance [GJR93]; Bollerslev (1987) for Student-t errors [BOLL87].

**DOI or source.** 10.1111/j.1540-6261.1993.tb05128.x and 10.2307/1925546. The variance equation and Student-t likelihood match the [arch documentation](https://arch.readthedocs.io/en/latest/univariate/univariate_volatility_modeling.html) [ARCHDOC].

**Equations.** `PUBLISHED`, in the common modern form:
```
ε[t] = sqrt(h[t]) · z[t]
h[t] = ω + (α + γ · 1{ε[t−1] < 0}) · ε[t−1]² + β · h[t−1]
```
`ADAPTED`:
```
r[t] = rf[t] + μ + ε[t]
z[t] = T(ν) · sqrt((ν − 2)/ν)
ω    = V · (1 − α − β − γ/2)
I[t] = I[t−1] · (1 + r[t])
```
The 1993 paper marks positive shocks with its indicator. The form here marks negative shocks, so γ has the opposite sign.

**Variables.** `r` total simple return; `rf` daily cash return; `ε` shock; `h` variance; `z` standardised shock with variance 1; `T(ν)` Student-t draw; `I` total-return index.

**Parameters and units.** `μ` equity premium per trading day; `α, β, γ` no unit; `V` long-run daily variance; `ν` degrees of freedom. No values approved.

**Estimation.** Maximum likelihood on daily returns, with `V` fixed to the variance of a stated sample. `μ` is set separately from long-run evidence because short samples estimate it poorly.

**Required data.** Daily KLCI total returns with dividends, and a short-term Malaysian interest rate. Licence unresolved.

**Initial and boundary conditions.** `h[0] = V`, or a stated stress level. Require `ω > 0`, `α ≥ 0`, `α + γ ≥ 0`, `β ≥ 0`, `ν > 4`, `α + β + γ/2 < 1`. A return at or below −100% is redrawn and counted; more than 1 per million fails the run.

**Assumptions.** Constant premium, symmetric shocks, one volatility process, parameters stable over the scenario.

**Empirical evidence.** Asymmetry and t-errors were supported for IBM [HANLUN05] and for the KLCI [JEFRIE20, VLAB]. **Our implementation has not been validated.**

**Known limitations.** Persistence near 1 makes long-run volatility fragile. Volatility memory fades faster than some data suggest. No economic cause for shocks. Cannot forecast direction.

**Computational complexity.** O(paths × days). Measured: 10,000 paths of 10 years in 1.1 seconds on one processor core with NumPy.

**Alternatives considered.** GBM, GARCH, Heston, Merton, regime switching, regime-switching GARCH, agent-based. See registry.

**Reason for selection.** Simplest model that covers heavy tails, clustering and asymmetry and can be estimated from closing prices.

**Modifications for the game.** Variance anchoring; simple returns; scenario start level chosen from historical percentiles.

**Pseudocode.** ```
h = h0; rng = seeded(scenario_id, version, path)
for each trading day:
    z = student_t(rng, nu) * sqrt((nu-2)/nu)
    e = sqrt(h) * z
    index *= 1 + rf + mu + e
    h = omega + (alpha + gamma*(e < 0))*e*e + beta*h
```

**Tests required.** Unit: with α=β=γ=0 variance equals V; same seed gives identical output; constraints rejected when violated. Integration: recover known parameters from simulated data; tests V1 to V6 in `VALIDATION_REPORT.md`.

## FIN-02: Individual shares: factor model

**Simulation purpose.** Generate related but distinct share returns, so diversification works for the right reason.

**Original research.** Sharpe (1964) for the one-factor case [SHARPE64]; Fama and French (1993) [FF93].

**DOI or source.** 10.2307/2977928 and 10.1016/0304-405X(93)90023-5.

**Equations.** `PUBLISHED`:
```
R[i,t] − RF[t] = a[i] + b[i]·(RM[t] − RF[t]) + s[i]·SMB[t] + h[i]·HML[t] + e[i,t]
```
`ADAPTED` for the first build, one factor only:
```
R[i,t] = rf[t] + b[i]·(r_mkt[t] − rf[t]) + u[i,t],   a[i] = 0
corr(i,j | t) = b[i]·b[j]·h[t] / sqrt((b[i]²·h[t] + q[i]) · (b[j]²·h[t] + q[j]))
```

**Variables.** `R` share return; `RM` market return; `SMB`, `HML` size and value factors; `e`, `u` company-specific shock; `h[t]` market variance from FIN-01; `q[i]` company-specific variance.

**Parameters and units.** `b, s, h[i]` sensitivities, no unit; `q` daily variance. No values approved.

**Estimation.** Regression on monthly returns, pulled toward the sector average. Size and value factors wait for tested Malaysian factor data.

**Required data.** Share returns including delisted companies, market returns, cash rate, later size and value factors.

**Initial and boundary conditions.** New companies start with sector-average values. The value-weighted average of `b` must equal 1.

**Assumptions.** Linear exposure; company shocks independent of the market and of each other; no hidden excess return.

**Empirical evidence.** Three factors explain most variation in US portfolios [FF93]; supported for Bursa portfolios in one study [ROHUMA23]. Rising correlation with volatility is consistent with [FORRIG02].

**Known limitations.** US portfolio fit does not transfer to single shares. Industry links beyond the market are missing. May understate joint falls [ANGCHEN02].

**Computational complexity.** O(paths × days × shares × factors). Measured: 30 shares, 1,000 paths, 1 year in 0.13 seconds.

**Alternatives considered.** DCC, copulas, independent shares, five factors [FF15].

**Reason for selection.** Few parameters, explains systematic and company-specific risk directly, and makes contagion a result instead of an extra rule.

**Modifications for the game.** `a[i] = 0`, so no share is secretly better after risk. All companies are fictional.

**Pseudocode.** ```
for each day:
    m = market_return - rf
    for each share i:
        r[i] = rf + b[i]*m + sqrt(q[i])*student_t_std(rng, nu_i)
```

**Tests required.** Unit: correlation formula matches simulation; weighted sensitivities equal 1. Integration: index equals the weighted sum of shares within tolerance; risk falls with number of holdings and levels off; test V7 and V8.

## FIN-03: Trading costs

**Simulation purpose.** Charge realistic costs, so that frequent trading has its true price.

**Original research.** Fee schedules are institutional facts. Impact: Almgren et al. (2005) [ALMGREN05].

**DOI or source.** [Almgren text](https://www.cis.upenn.edu/~mkearns/finread/costestim.pdf); fee sources in `DATA_SOURCES.md`.

**Equations.** `ACCOUNTING`:
```
cost = max(brokerage_min, brokerage_rate·N) + min(clearing_rate·N, clearing_cap)
     + min(stamp_rate·ceil(N/1000)·1000, stamp_cap) + half_spread·N
```
`PUBLISHED`, switched off by default:
```
I = γ·σ·(X/V)·(Θ/V)^(1/4)
J = I/2 + sgn(X)·η·σ·|X/(V·T)|^(3/5)
```

**Variables.** `N` trade value; `X` shares traded; `V` average daily volume; `Θ` shares outstanding; `σ` daily volatility; `T` trade duration in days; `I` permanent and `J` temporary impact.

**Parameters and units.** Fees in ringgit or fractions, each with start and end dates. US estimates: γ = 0.314 ± 0.041, η = 0.142 ± 0.0062.

**Estimation.** Fees are looked up. Spread needs Bursa quote data. Impact is not re-estimated for now.

**Required data.** Dated official fee tables; bid-ask quotes.

**Initial and boundary conditions.** Whole board lots where applicable. Trades above 10% of daily volume are refused, because the source gives no results beyond that.

**Assumptions.** Fees are known at trade time; the player is small.

**Empirical evidence.** Heavy traders earned about 7 percentage points a year less than the market in US data [BARODE00].

**Known limitations.** Impact term is from US large caps and explains under 1% of outcomes. **UNVALIDATED for Malaysia.** Spread data not found yet.

**Computational complexity.** O(1) per trade.

**Alternatives considered.** Flat percentage; zero cost; square-root impact, which the source rejected.

**Reason for selection.** Fees are verifiable. Keeping impact off avoids false precision.

**Modifications for the game.** Limit on trade size. Broker schedule can be chosen.

**Pseudocode.** ```
rules = fee_table.valid_on(trade_date, broker, security_type)
cost = brokerage(rules, N) + clearing(rules, N) + stamp(rules, N) + half_spread*N
```

**Tests required.** Unit: caps, minimums and rate changes on their exact dates. Integration: cash paid equals trade value plus costs, to the sen.

## PRT-01: Performance measurement

**Simulation purpose.** Measure investment decisions separately from money added or spent in real life.

**Original research.** CFA Institute, GIPS standards (2020), rules 2.A.23 and 2.A.24: value at large cash flows and link sub-periods geometrically [GIPS20]. Sharpe ratio: Sharpe (1994) [SHARPE94], who notes that the sample standard deviation can be used.

**DOI or source.** [GIPS standards](https://www.gipsstandards.org/wp-content/uploads/2021/03/2020_gips_standards_firms.pdf).

**Equations.** `PUBLISHED`, standard definitions pending a check against the source:
```
r[k]  = (V_end[k] − V_start[k]) / V_start[k]      between external cash flows
TWR   = Π(1 + r[k]) − 1
SR    = mean(r − rf) / sd(r − rf)
MDD   = max over t of (1 − W[t] / max(W[s], s ≤ t))
```
`W` is the time-weighted index, not the account balance.

**Variables.** `V` portfolio value just before or after a cash flow; `r[k]` sub-period return; `rf` cash return.

**Parameters and units.** Annualisation uses 252 trading days, a convention.

**Estimation.** None.

**Required data.** Daily valuations and all external cash flows.

**Initial and boundary conditions.** A period starting with zero or negative value has no defined return and is excluded with a visible note.

**Assumptions.** Portfolio is valued at every external cash flow.

**Empirical evidence.** Not applicable, measurement only.

**Known limitations.** Sharpe ratio misleads for skewed or smoothed returns. Short histories give very uncertain ratios.

**Computational complexity.** O(days).

**Alternatives considered.** Money-weighted return, which mixes skill with deposit timing; shown as secondary.

**Reason for selection.** It is how paying a real bill avoids lowering the player's investment score.

**Modifications for the game.** Real income and expenses are classed as external cash flows.

**Pseudocode.** ```
on external_flow or day_end:
    index *= value_before_flow / value_after_last_flow
    peak = max(peak, index); mdd = max(mdd, 1 - index/peak)
```

**Tests required.** Unit: a deposit or withdrawal leaves the return unchanged. Integration: a month of heavy real spending gives the same score as one without it, for the same holdings.

## PRT-02: Long-term wealth ranges: stationary bootstrap

**Simulation purpose.** Show a range of possible long-term outcomes, never a single projected figure.

**Original research.** Politis and Romano (1994) [POLROM94].

**DOI or source.** 10.1080/01621459.1994.10476870. Algorithm confirmed in Politis and White (2004) [POLWHI04].

**Equations.** `PUBLISHED`:
```
block length L ~ Geometric(p), mean 1/p
block start    ~ Uniform over the sample, wrapping at the end
```
`ADAPTED`, uncertainty about the average return, one draw per path:
```
s = (mean(x*) − mean(x)) · sqrt(v/χ²(v)) / sqrt(1 − 2b/n),   v = n/(2b) − 1
```
`ACCOUNTING`:
```
W[t+1] = max(W[t] · (1 + r[t+1] + s) + C[t+1], 0)
```
`x` is the return history of length `n`, `x*` a resampled history and `b` the mean block length. Including this uncertainty follows Pástor and Stambaugh (2012) [PASSTA12]. Barberis (2000) [BARB00] is listed for reading. The formula is our own small-sample adaptation and assumes nearly uncorrelated returns.

**Variables.** `W` wealth; `C` contribution or withdrawal; `r` resampled real portfolio return.

**Parameters and units.** `p` per month. Mean block length starts from the Politis-White rule with its 2009 correction [PATTON09], then is tested. Default 6 months after test V9b.

**Estimation.** None beyond block length. The median premium can be re-centred, with the change shown.

**Required data.** Long monthly real returns for shares, bonds, cash and inflation, sampled together.

**Initial and boundary conditions.** Wealth stops at zero.

**Assumptions.** The future is drawn from the same pool as the past.

**Empirical evidence.** Coverage must be tested by us.

**Known limitations.** Assumes the true average return is stable over time. Cannot create an event worse than its building blocks. A short Malaysian history gives few independent decades. History from surviving markets is optimistic.

**Computational complexity.** O(paths × months).

**Alternatives considered.** Normal Monte Carlo, FIN-01 simulation.

**Reason for selection.** Few assumptions, and keeps shares, bonds and inflation moving together.

**Modifications for the game.** Always shows the 5th, 25th, 50th, 75th and 95th percentiles and the chance of a shortfall.

**Pseudocode.** ```
i = random_index()
for each month:
    if rng() < p: i = random_index()
    else: i = (i + 1) mod n
    W = max(W * (1 + r[i] + s) + C, 0)      # s drawn once per path
```

**Tests required.** Unit: average block length equals 1/p; same seed, same result. Integration: compare ranges with FIN-01 and explain gaps; test V9.

## PRT-03: Loss risk: VaR and CVaR

**Simulation purpose.** Show how much could be lost in a bad period, and how bad the worst cases are on average.

**Original research.** Rockafellar and Uryasev (2000) [ROCKUR00].

**DOI or source.** 10.21314/JOR.2000.038.

**Equations.** `PUBLISHED`, equations 4 and 9:
```
F(x, a) = a + 1/(1 − B) · ∫ [f(x, y) − a]+ p(y) dy
F̃(x, a) = a + 1/(q·(1 − B)) · Σ[k=1..q] [f(x, y[k]) − a]+
CVaR(x) = min over a of F(x, a)
```

**Variables.** `x` portfolio weights; `y` outcomes; `f` loss; `a` threshold; `q` number of samples; `[·]+` positive part.

**Parameters and units.** `B` confidence level, shown at 95% and 97.5%.

**Estimation.** Computed from simulated or historical losses.

**Required data.** Return samples from FIN-01, FIN-02 or history.

**Initial and boundary conditions.** At least 100 samples beyond the threshold, otherwise the result is withheld.

**Assumptions.** Samples represent the risk being measured.

**Empirical evidence.** Optimisation result is mathematical. Accuracy depends on the return model and must be backtested.

**Known limitations.** Tail averages are noisy. Says nothing about events outside the samples.

**Computational complexity.** O(q log q) for a fixed portfolio; a linear programme for optimisation.

**Alternatives considered.** VaR alone; standard deviation.

**Reason for selection.** VaR hides the size of losses beyond the threshold.

**Modifications for the game.** Shown in ringgit with a confidence interval.

**Pseudocode.** ```
losses = sort(-returns * value)
a = quantile(losses, B)
cvar = a + mean(max(losses - a, 0)) / (1 - B)
```

**Tests required.** Unit: matches the known answer for a normal distribution; CVaR is never below VaR. Integration: coverage tests [KUPIEC95, CHRIST98], after those are read; test V10.

## PRT-04: Allocation: equal weight and shrunk mean-variance

**Simulation purpose.** Teach diversification, and show why optimised portfolios often disappoint.

**Original research.** Markowitz (1952) [MARKO52]; Ledoit and Wolf (2004) [LEDWOLF04]; DeMiguel et al. (2009) [DEMIG09].

**DOI or source.** 10.1016/S0047-259X(03)00096-4; 10.1093/rfs/hhm075.

**Equations.** `PUBLISHED`:
```
S* = (b²/d²)·m·I + (a²/d²)·S,   a² + b² = d²
```
Standard form, to be checked against [MARKO52]:
```
minimise  w'S*w   subject to  w'μ ≥ target,  Σw = 1,  w ≥ 0
equal weight:  w[i] = 1/N
```

**Variables.** `w` weights; `S` sample covariance; `S*` shrunk covariance; `m` average variance; `I` identity matrix; `μ` expected returns.

**Parameters and units.** Shrinkage `b²/d²` between 0 and 1, computed from data.

**Estimation.** Formula from the paper. Expected returns come from the player or an equal assumption, never from recent performance.

**Required data.** Monthly returns for the chosen assets.

**Initial and boundary conditions.** No borrowing or short selling at first.

**Assumptions.** Only average return and variance matter; one period.

**Empirical evidence.** No optimised model consistently beat equal weight across seven datasets [DEMIG09].

**Known limitations.** Very sensitive to expected returns. Single-period.

**Computational complexity.** O(N³) per solution, negligible for up to 100 assets.

**Alternatives considered.** Plain mean-variance, minimum CVaR, multi-period optimisation (later).

**Reason for selection.** Follows the evidence on real performance.

**Modifications for the game.** Shows a band of near-equal portfolios instead of one best answer.

**Pseudocode.** ```
S_star = shrink(S)
w = solve_qp(S_star, mu, target, long_only=True)
report(w, equal_weight, resampled_band)
```

**Tests required.** Unit: weights sum to 1; shrunk matrix is positive definite. Integration: rolling out-of-sample comparison with equal weight after costs; test V11.

## PRT-05: Share valuation: discounted cash flow

**Simulation purpose.** Teach how cash flows, growth and discount rates drive value.

**Original research.** Williams (1938) and Gordon (1962), as set out in D'Amico and De Blasis (2020) [DAMICO20]. The originals have not been read.

**DOI or source.** [arXiv:2001.00465](https://arxiv.org/pdf/2001.00465).

**Equations.** `ACCOUNTING`:
```
V = Σ[t=1..n] CF[t]/(1 + k)^t + TV/(1 + k)^n
TV = CF[n]·(1 + g)/(k − g)
```

**Variables.** `CF` cash flow to shareholders; `k` required return; `g` long-run growth; `TV` terminal value.

**Parameters and units.** `k`, `g` per year.

**Estimation.** `k` from the cash rate plus sensitivity times premium. `g` no higher than long-run nominal economic growth.

**Required data.** Company accounts; interest rates.

**Initial and boundary conditions.** Require `k > g`. Refuse when `k − g` is below 1 percentage point, an `ADAPTED` safety limit.

**Assumptions.** Steady growth after year n. The review warns that this suits stable firms and fails as `g` nears `k`.

**Empirical evidence.** None claimed. It is an identity whose inputs are uncertain.

**Known limitations.** Results swing widely with small changes in `k − g`.

**Computational complexity.** O(n).

**Alternatives considered.** Price multiples, dividend discount.

**Reason for selection.** Most transparent link between business results and value.

**Modifications for the game.** Always shown as a range over `k` and `g`.

**Pseudocode.** ```
for k in k_range: for g in g_range:
    values.append(dcf(cf, k, g))
report(percentiles(values))
```

**Tests required.** Unit: matches a hand-worked example; refuses k ≤ g. Integration: a simulated company's value uses the same cash flows as its accounts.
