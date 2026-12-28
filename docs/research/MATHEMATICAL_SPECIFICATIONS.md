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

# Virtual economy, stage 1

Added 24 December 2026. Built in `research_prototype/capitalworld_sim/economy.py`. **Uncalibrated and not empirically validated.** Results are in `VALIDATION_REPORT.md`.

## ECO-01: Goods prices and output

**Simulation purpose.** Decide what each firm charges, and when it wants more or fewer workers.

**Original research.** Lengnick (2013) [LENGNICK13]. The rule first proposed, from Assenza, Delli Gatti and Grazzini (2015) [ASSENZA15], was built and set aside. See Alternatives.

**DOI or source.** [10.1016/j.jebo.2012.12.021](https://doi.org/10.1016/j.jebo.2012.12.021).

**Equations.** `PUBLISHED`:
```
mc = w/(21·λ)
stock < φ_low·d  → open one job;   if p < ϕ_high·mc: p ← p·(1 + ν)
stock > φ_high·d → dismiss one;    if p > ϕ_low·mc:  p ← p·(1 − ν)
ν ~ U(0, ϑ), and a price change happens with probability θ
stock ← stock + λ·workers − sales, each day
```

**Variables.** `p` price; `w` monthly wage; `mc` labour cost of one good; `stock` unsold goods; `d` goods asked for last month; `ν` price step.

**Parameters and units.** λ 3 goods per worker per day; φ_low 0.25 and φ_high 1 month of demand; ϕ_low 1.025 and ϕ_high 1.15 times cost; ϑ 0.02 per month; θ 0.75. All `UNCALIBRATED` for any real country.

**Estimation.** Published values. The symbols were lost in the copy read, so the values were matched by table order and confirmed in a master's thesis that rebuilds the model ([Aalto](https://sal.aalto.fi/publications/pdf-files//theses/mas/tle%2026_public.pdf)).

**Required data.** None.

**Initial and boundary conditions.** Prices within 2% of each other, stock of 0.6 months, 20-year warm-up discarded. Prices stay above zero and stock never goes below zero.

**Assumptions.** Labour is the only input, one kind of good, and firms know their own cost and stock only.

**Empirical evidence.** The paper compares price changes with US studies. Our build does not match that figure (R3).

**Known limitations.** The upper limit on price over cost is a rule, so competition cannot set markups freely. After a very large rise in money, prices catch up slowly.

**Computational complexity.** O(firms) per month.

**Alternatives considered.** The Assenza rule, joined to this model by us, ended in lasting mass unemployment in all 4 trial worlds. It was designed with banks, machines, unstorable goods and a fixed wage, so this says our combination fails, not that the paper is wrong. Retest in stage 2.

**Reason for selection.** The only screened combination that stayed stable.

**Modifications for the game.** Money and goods are whole numbers so accounts are exact. A firm with no staff may open a job (`ADAPTED`).

**Pseudocode.** ```
for firm: compare stock with last month's demand
    low: open job, maybe raise price;  high: dismiss next month, maybe cut price
```

**Tests required.** Unit: prices above the limit do not rise. Integration: E2, E3, E4, E5.

## ECO-02: Jobs and wages

**Simulation purpose.** Match people to jobs and move wages.

**Original research.** Lengnick (2013) [LENGNICK13].

**DOI or source.** [10.1016/j.jebo.2012.12.021](https://doi.org/10.1016/j.jebo.2012.12.021).

**Equations.** `PUBLISHED`:
```
job unfilled last month            → w ← w·(1 + μ)
fully staffed for γ months or more → w ← w·(1 − μ),   μ ~ U(0, δ)
reservation wage: ω ← max(ω, income) if employed;  ω ← 0.9·ω if unemployed
```

**Variables.** `w` posted wage; `ω` lowest wage a person accepts; `μ` wage step.

**Parameters and units.** δ 0.019 per month; γ 24 months; β 5 firms visited per month when unemployed; π 0.1 chance per month of looking while content; 1 when paid below ω. `UNCALIBRATED`.

**Estimation.** Published values.

**Required data.** None.

**Initial and boundary conditions.** Everyone starts employed. One hire and one dismissal per firm per month at most.

**Assumptions.** Everyone is equally able and works the same hours.

**Empirical evidence.** Produces downward Phillips and Beveridge curves in 10 of 10 worlds (R5). This matches the direction found in real economies, not the size.

**Known limitations.** Unemployment is lower than in real economies. The paper says the same of its own results. No skills, contracts or minimum wage.

**Computational complexity.** O(job seekers) per month.

**Alternatives considered.** Productivity-linked wages [DOSI10].

**Reason for selection.** Emergent unemployment and wages from very few rules.

**Modifications for the game.** Three readings of unclear text, all `ADAPTED`: an unemployed person compares an offer with ω; demand counts goods asked for; and a firm short of cash pays less for that month only. The last was chosen after a permanent cut failed to give the published curves.

**Pseudocode.** ```
adjust wages; carry out last month's dismissals
for person in random order: visit firms; accept an open job if the pay is enough
```

**Tests required.** Unit: ω falls 10% when unemployed. Integration: R1, R5, R6, E6.

## ECO-03: Household spending and choice of shops

**Simulation purpose.** Decide how much each household spends and where.

**Original research.** Lengnick (2013) [LENGNICK13].

**DOI or source.** [10.1016/j.jebo.2012.12.021](https://doi.org/10.1016/j.jebo.2012.12.021).

**Equations.** `PUBLISHED`:
```
c = min((m/P)^α, m/P) per month, spread over 21 days
switch shop if p_new ≤ (1 − ξ)·p_old
```

**Variables.** `m` cash; `P` average price at the household's shops; `c` goods wanted.

**Parameters and units.** α 0.9; 7 shops each; ξ 0.01; 0.25 chance per month of comparing prices; 0.25 chance of dropping a shop that ran out. `UNCALIBRATED`.

**Estimation.** Published values.

**Required data.** None.

**Initial and boundary conditions.** Cash starts at the level where demand equals full output. Nobody spends more than they hold.

**Assumptions.** Spending depends on cash, not on expected income. No borrowing.

**Empirical evidence.** None claimed for the rule itself.

**Known limitations.** Smooth budget over the month. Households do not plan for retirement or risk.

**Computational complexity.** O(households) per day.

**Alternatives considered.** The Assenza rule (smoothed income plus 5% of savings) caused lasting mass unemployment in all 4 trial worlds. In an economy with fixed money and no lending, spending more than income every month pushes against the money supply. Buffer-stock saving [CARROLL97] remains open.

**Reason for selection.** Stable without banks.

**Modifications for the game.** All first visits of a day are served before second visits (`ADAPTED`, for speed).

**Pseudocode.** ```
for day: households in random order visit one of their shops,
    then others until 95% served, out of money, or out of shops
```

**Tests required.** Unit: first come first served, never oversells. Integration: E2b, E3.

## ECO-04: Shared accounts

**Simulation purpose.** Make every payment leave one account and enter another.

**Original research.** Stock-flow consistent modelling: Caiani and others (2016) [CAIANI16]; Nikiforos and Zezza (2017) [NIKZEZ17].

**DOI or source.** See `references.csv`.

**Equations.** `ACCOUNTING`:
```
Σ household changes + Σ firm changes = 0, for each kind of payment
closing balance = opening balance + Σ recorded flows, for each account
closing stock = opening stock + made − sold
profit paid = max(0, cash − χ·wage bill), shared in proportion to cash held
```
The last line is `PUBLISHED` [LENGNICK13]; the rest are identities.

**Variables.** Whole money units; goods in thousandths.

**Parameters and units.** χ 0.1 of the monthly wage bill, `UNCALIBRATED`.

**Estimation.** Not needed for the identities.

**Required data.** None.

**Initial and boundary conditions.** No negative balance. Any mismatch stops the run.

**Assumptions.** All profit goes to households, more to those with more cash.

**Empirical evidence.** Not applicable. It is an identity.

**Known limitations.** Ownership is not yet by share. That comes with the share market. Money is fixed because there is no bank.

**Computational complexity.** O(households + firms) per kind of payment.

**Alternatives considered.** None acceptable.

**Reason for selection.** Makes lost or invented money detectable.

**Modifications for the game.** Your copied real income and spending will enter through a named outside account. The stage 1 economy is not yet joined to `ledger.py`.

**Pseudocode.** ```
post(name, household_changes, firm_changes): refuse unless the sum is zero
close_month(): recheck every account from its flows
```

**Tests required.** Unit: an unbalanced entry is refused; a hidden change is caught. Integration: E1.

# Virtual economy, stage 2

Added 24 December 2026. Built in `research_prototype/capitalworld_sim/credit.py`. **Uncalibrated and not empirically validated.**

## ECO-05: Machines and investment

**Simulation purpose.** Limit output by machines as well as workers, and decide when shops buy machines.

**Original research.** Assenza, Delli Gatti and Grazzini (2015) [ASSENZA15]; response to interest rates from Chirinko, Fazzari and Meyer (1999) [CHIRINKO99].

**DOI or source.** [10.1016/j.jedc.2014.07.001](https://doi.org/10.1016/j.jedc.2014.07.001). The working paper version was read, through a page reader. [10.1016/s0047-2727(99)00024-9](https://doi.org/10.1016/s0047-2727(99)00024-9).

**Equations.** `PUBLISHED`, with months in place of quarters:
```
K̄ ← ν·K̄ + (1 − ν)·(machines in use)
wanted machines = K̄/ω
```
`ADAPTED`:
```
purchase each month I = a·(K̄/ω − K) + δ·K̄
wear = δ·K,  whether or not the machines are used
```
The paper lets a quarter of firms buy each quarter. Here every shop buys monthly and closes a share a of its gap, because lumpy timing with only 100 shops made the total jump. `K̄/ω` is multiplied by `(user cost / normal user cost)^(−ε)`, where user cost = 12δ + μ·(policy rate) − inflation.

**Variables.** `K` machines owned; `K̄` smoothed use; `I` machines ordered.

**Parameters and units.** ω 0.85; a 0.5, our choice; δ 1/60 per month, from the 20-quarter life in CAIANI16; ν 0.5^(1/3); ε 0.25; 2 makers visited; one work place embodies 9 months of one worker's output, from κ = 1/3 per quarter. `UNCALIBRATED`.

**Estimation.** Published values turned into monthly ones by us.

**Required data.** None.

**Initial and boundary conditions.** 85% of machines in use. No job can be opened without a free work place.

**Assumptions.** Workers and machines are used in fixed proportion. Machines are all alike.

**Empirical evidence.** The −0.25 response is an estimate from US firms.

**Known limitations.** Workers and machines cannot replace each other.

**Computational complexity.** O(firms) per month.

**Alternatives considered.** Profit and capacity use [CAIANI16].

**Reason for selection.** Belongs to the same published model as the credit rules.

**Modifications for the game.** 10 machine makers instead of 50, because 1,000 households support fewer. Makers smooth irregular orders and keep three months of pay in cash, a hypothetical amount.

**Pseudocode.** ```
shops chosen at random compare wanted and owned machines, borrow if short of cash,
visit two makers and buy from the cheaper one first
```

**Tests required.** Unit: no job without a machine. Integration: E10a, P1.

## ECO-06: Bank and loans

**Simulation purpose.** Create money by lending, charge for risk and limit loans.

**Original research.** Assenza, Delli Gatti and Grazzini (2015) [ASSENZA15].

**DOI or source.** [10.1016/j.jedc.2014.07.001](https://doi.org/10.1016/j.jedc.2014.07.001). The working paper version was read, through a page reader.

**Equations.** `PUBLISHED`:
```
debt share λ = (L + F)/(E + L + F)
chance of failing φ(λ): logistic, refitted yearly on the last 10 years
rate r = μ·[(1 + i/θ)/Ξ − θ],  Ξ = (1 − (1 − θ)^(T+1))/θ,  T = 1/φ
new loan ≤ (ζ·E_bank)/φ − L
```
The copy read was ambiguous about brackets. This reading was accepted because a loan with no risk then costs exactly μ·i.

**Variables.** `L` debt; `F` cash needed; `E` net worth; `i` monthly policy rate.

**Parameters and units.** θ 0.05/3 repaid per month; μ 1.2; ζ 0.002. `UNCALIBRATED`.

**Estimation.** Published values, monthly. The first guess of φ is ours and has a weak hold on the later fits.

**Required data.** None.

**Initial and boundary conditions.** Loans start at half the value of machines. All money is matched by loans or government debt.

**Assumptions.** One bank. Deposits earn nothing. Everyone is a depositor.

**Empirical evidence.** None claimed beyond the paper.

**Known limitations.** No bank competition, no bank runs, no household loans.

**Computational complexity.** O(firms) per month.

**Alternatives considered.** Loan limit tied to sales [DOSI10].

**Reason for selection.** Risk is priced from failures seen inside the simulation, not from a fixed table.

**Modifications for the game.** One failure curve for all firms instead of two. The bank pays out profit above a capital target of 20% of loans, but keeps it while it is turning borrowers away. Without this, a lending freeze could empty the economy.

**Pseudocode.** ```
estimate failure chance from debt share; lend up to the limit; blend the new rate with the old
```

**Tests required.** Unit: a loan creates a deposit; risk raises the rate; a riskless loan costs μ·i. Integration: E8a, E8b.

## ECO-07: Business failure and replacement

**Simulation purpose.** Let firms fail, and share the loss.

**Original research.** Net worth below zero [ASSENZA15]; inability to pay wages or debts [CAIANI16].

**DOI or source.** [10.1016/j.jedc.2014.07.001](https://doi.org/10.1016/j.jedc.2014.07.001). The working paper version was read, through a page reader. [10.1016/j.jedc.2016.06.001](https://doi.org/10.1016/j.jedc.2016.06.001).

**Equations.** ```
fail if net worth < 0, or wages, interest or repayment are not paid in full     PUBLISHED triggers
bank loss = debt − cash taken − sale of machines                               ACCOUNTING
```

**Variables.** Net worth = cash + machines + stock − debt.

**Parameters and units.** Machines are sold at 50% of book value, the same cut as CAIANI16. `UNCALIBRATED`.

**Estimation.** None.

**Required data.** None.

**Initial and boundary conditions.** A firm with no net worth and no debt still fails if it cannot pay staff.

**Assumptions.** The shop closes and its staff lose their jobs. New owners restart it at once, paid for by households in proportion to deposits.

**Empirical evidence.** None claimed.

**Known limitations.** New owners always appear at once, so the number of shops never changes. CAIANI16 requires both conditions, while either one is enough here.

**Computational complexity.** O(failures) per month.

**Alternatives considered.** Keeping all staff at failure is available as a switch.

**Reason for selection.** Net worth alone gave almost no failures in trials.

**Modifications for the game.** A bank whose capital falls below a quarter of its target is rescued by the government, and the rescue is recorded.

**Pseudocode.** ```
take cash, sell machines to new owners, write off the rest against bank capital
```

**Tests required.** Unit: debt is cleared and the bank bears the loss. Integration: E11, E14.

## ECO-08: Central bank rate

**Simulation purpose.** Raise rates when prices rise fast and cut them in slumps.

**Original research.** Taylor (1993) [TAYLOR93]; smoothing as in [MCNELIS23].

**DOI or source.** [10.1016/0167-2231(93)90009-L](https://doi.org/10.1016/0167-2231(93)90009-L).

**Equations.** `PUBLISHED`, with smoothing:
```
goal = r* + π + 0.5·(π − π*) + 0.5·gap
rate ← max(0, 0.8·rate + 0.2·goal), each quarter
```

**Variables.** `π` price change over 12 months; `gap` last quarter's sales against their five-year average.

**Parameters and units.** r* 2%, π* 2% a year. The five-year average and the 0.8 are ours. `UNCALIBRATED`.

**Estimation.** Taylor's own coefficients.

**Required data.** None. It reads the simulated economy only.

**Initial and boundary conditions.** Starts at 4%. Never below zero.

**Assumptions.** The central bank sees prices without delay.

**Empirical evidence.** Taylor's rule described US policy from 1987 to 1992.

**Known limitations.** It works through loan costs and investment only, and households do not react. See test E6 for how it compares with a fixed rate.

**Computational complexity.** O(1).

**Alternatives considered.** Fixed rate, kept as a switch.

**Reason for selection.** Simple, published and easy to explain.

**Modifications for the game.** None beyond smoothing.

**Pseudocode.** ```
every third month: measure inflation and gap, move a fifth of the way to the goal
```

**Tests required.** Integration: P1, P2, E6.

## ECO-09: Taxes, benefits and public debt

**Simulation purpose.** Support people without work and give savers a safe asset.

**Original research.** Benefits as a share of the average wage [DOSI10, CAIANI16]. The tax rule is ours.

**DOI or source.** [10.1016/j.jedc.2010.06.018](https://doi.org/10.1016/j.jedc.2010.06.018).

**Equations.** ```
benefit = 0.4 × average wage                                               PUBLISHED
tax rate = average benefit and interest cost over 10 years
           + c·(debt/monthly income − D),  between 0% and 50%              ADAPTED
```

**Variables.** Debt and income in money.

**Parameters and units.** D 2.9 months of income; c 0.002. `UNCALIBRATED`, chosen on trial worlds.

**Estimation.** None.

**Required data.** None.

**Initial and boundary conditions.** Debt starts at its aim.

**Assumptions.** The bank holds all government debt.

**Empirical evidence.** None claimed for the tax rule.

**Known limitations.** D sets how much money there is to save, so it steers demand. See the safe-settings map in `VALIDATION_REPORT.md`.

**Computational complexity.** O(households) per month.

**Alternatives considered.** No government.

**Reason for selection.** Without steady public debt there is too little money to save, and demand falls short.

**Modifications for the game.** None.

**Pseudocode.** ```
pay benefits; collect tax; add interest to debt; adjust next month's tax rate
```

**Tests required.** Unit: only people without work receive benefits. Integration: E6, E13.

## Changes to ECO-01 and ECO-03 in stage 2
- **Productivity** differs between shops: log spread 0.2, with 80% of a gap left after a year. US data suggest a spread above 0.2 and persistence of 0.75 to 0.80 for related measures [FOSTER08]. No common shock is ever added.
- **Cost** includes wear and loan interest, spread over normal output (`ADAPTED`). When sales drop, these costs are no longer covered, so slumps squeeze profit.
- **Pay** is not cut while a shop wants more staff but lacks machines (`ADAPTED`).
- **Spending** follows CAIANI16, `PUBLISHED`: `c = a·(income after tax) + b·(deposits)`, with a = 0.38581 and b = 0.25 per quarter, used here as 0.25/3 per month.
- **Dividends** are all spare cash, as in LENGNICK13, unless net worth would fall below 5% of assets (`ADAPTED`).

# Virtual economy, stage 3

Added 25 December 2026. Built in `research_prototype/capitalworld_sim/equity.py`. **Uncalibrated and not empirically validated.**

## MKT-01: Investors and share prices

**Simulation purpose.** Let share prices come from investors who switch between two ways of trading.

**Original research.** Franke and Westerhoff (2012) [FRANKE12], version DCA-HPM. Shocks shared by several shares follow the idea in Schmitt and Westerhoff (2014) [SCHWES14].

**DOI or source.** [10.1016/j.jedc.2011.10.004](https://doi.org/10.1016/j.jedc.2011.10.004), working paper version read. [10.1016/j.jedc.2014.05.009](https://doi.org/10.1016/j.jedc.2014.05.009), working paper version read through a page reader.

**Equations.** `PUBLISHED` for one market:
```
value traders   d_f = φ·(v − p) + ε_f
trend followers d_c = χ·(p − p₋₁) + ε_c
price           p₊₁ = p + μ·[n·d_f + (1 − n)·d_c]
mood            a = α_n·(2n − 1) + α_0 + α_p·(p − v)²
share on value  n₊₁ = 1/(1 + e^(−a))
```
`ADAPTED` for 100 companies:
```
ε_i = σ·(shared shock + k·own shock_i)
mood uses the average gap of all companies, so n is the same for every share
```

**Variables.** `p` log share price; `v` log value per share; `n` part of investors trading on value.

**Parameters and units.** φ 0.12; χ 1.5; α_0 −0.327; α_n 1.79; α_p 18.43; σ_f 0.758; σ_c 2.087; μ 0.01, all published, per day. k 0.35, chosen on trial worlds. `UNCALIBRATED` for this economy.

**Estimation.** Published values were estimated for the S&P 500, 1980 to 2007. k was set so that company news outweighs mispricing [VUOLT02] and cheap shares are not a sure win.

**Required data.** None. Values come from the companies inside the simulation.

**Initial and boundary conditions.** The market opens after 240 months with every price at value and half of the investors on each side.

**Assumptions.** Two kinds of investor. Everyone sees the same company value. No borrowing and no short selling.

**Empirical evidence.** The source matched heavy tails and lasting turbulence in the S&P 500. No match is claimed for this version beyond the tests in `VALIDATION_REPORT.md`.

**Known limitations.** Falls are no more turbulent than rises, unlike real markets. All shares share one mood. Company sectors do not exist.

**Computational complexity.** O(companies) per day.

**Alternatives considered.** Order book [CHIARELLA09]; GARCH market model FIN-01, kept as a benchmark.

**Reason for selection.** It won the source paper's contest between several versions, and its parts can be explained to a player.

**Modifications for the game.** 100 companies instead of one index, with shared and own shocks.

**Pseudocode.** ```
each day: publish due company reports; both groups form orders; dealer moves prices and fills orders; mood updates
```

**Tests required.** Unit: price equals value times gap; same seed, same market. Integration: M2 to M8.

## MKT-03: What a company is worth

**Simulation purpose.** Give investors a value for each company from its own accounts.

**Original research.** Ohlson (1995) [OHLSON95]: profit above or below normal fades at a steady rate. Equity premium from Fama and French (2002) [FAMFRE02].

**DOI or source.** [10.1111/j.1911-3846.1995.tb00461.x](https://doi.org/10.1111/j.1911-3846.1995.tb00461.x), formula taken from Ashton, Peasnell and Wang [ASHTON11], [10.1080/09638180.2010.493661](https://doi.org/10.1080/09638180.2010.493661). [10.1111/1540-6261.00437](https://doi.org/10.1111/1540-6261.00437), abstract read.

**Equations.** `PUBLISHED`: `V = book value + ω/(1 + r − ω)·(abnormal profit)`.

`ADAPTED`:
```
V_i = Ē/r_i + F_i/(1 + r_i − ω)
F_i = expected gap between company i's profit next year and the average Ē
    = Ē·Σ w_k·(gap in quarter k),  k = 1..4
r_i = real interest rate + premium + yearly chance of failure_i
```
Ohlson measures profit against a normal return on book value. Shops here pay out nearly all profit and own little, so profits of about four times book value are usual. Measured his way, companies would trade at under two years of profit. Profit is therefore measured against the average company.

**Variables.** `E` profit = change in net worth + dividends; `Ē` average over the last 12 months.

**Parameters and units.** Premium 4.32% a year, the paper's estimate from earnings growth; ω and w learned; real rate averaged over 60 months, our choice; least value 10% of an average company, our choice. When most companies lose money, the average profit used for scaling stays at 25% of its ten-year average or more, our choice. `UNCALIBRATED`.

**Estimation.** Every year, investors fit w and ω by least squares to the last ten years of reports. The chance of failure is the bank's own estimate from ECO-06.

**Required data.** Company accounts from the simulation.

**Initial and boundary conditions.** Before there are five years of reports, ω is 0.6, the value ASHTON11 calls consistent with most earlier work. At least one unit of average profit is assumed.

**Assumptions.** All investors use the same forecast. Reports arrive each quarter, on different days for different companies.

**Empirical evidence.** None claimed.

**Known limitations.** Interest rates of the last five years are treated as lasting forever. Small changes in the rate move all values.

**Computational complexity.** O(companies) per month, and one small regression a year.

**Alternatives considered.** PRT-05 with a fixed growth rate; the last 12 months of profit alone, which let recent winners beat the market.

**Reason for selection.** Uses only what companies report, handles losses, and links debt to price.

**Modifications for the game.** The formula is measured against average profit instead of book value.

**Pseudocode.** ```
yearly: fit weights to old reports; monthly: forecast next year's profit; value = average part + fading part
```

**Tests required.** Unit: value falls with debt and rises with profit. Integration: M5, M6, M9.

## MKT-04: The dealer and the share accounts

**Simulation purpose.** Fill orders, keep every share and every ringgit accounted for, and let trading become harder when the dealer is weak.

**Original research.** Order size from Gabaix and Koijen (2021) [GABKOI21]. Direction of the dealer effect from Comerton-Forde and others (2010) [COMFOR10].

**DOI or source.** [10.3386/w28967](https://doi.org/10.3386/w28967), part read. [10.1111/j.1540-6261.2009.01530.x](https://doi.org/10.1111/j.1540-6261.2009.01530.x), abstract read.

**Equations.** `ACCOUNTING`:
```
shares of investors + shares of dealer = 1,000,000 per company
cash of investors + cash of dealer = constant
```
`ADAPTED`:
```
shares ordered = order·μ/M·1,000,000
μ is multiplied by K^(−λ),  K = dealer capital / aim,  K kept between 0.25 and 4
```

**Variables.** `M` price rise in percent when investors buy 1% of a company; `K` relative capital.

**Parameters and units.** M 5, from the paper's estimate for the whole market (range 3 to 8; single shares are nearer 1); λ 0.5, hypothetical; dealer aims for 20% of shares and cash worth 20% of all companies, hypothetical. `UNCALIBRATED`.

**Estimation.** None for λ and the dealer's size.

**Required data.** None.

**Initial and boundary conditions.** Investors and the dealer start with cash of 20% of all company value each. This is an opening endowment held apart from the real side.

**Assumptions.** One dealer stands for everyone who provides liquidity. It quotes a new price as soon as a company reports.

**Empirical evidence.** New York dealers' data show wider spreads when dealers lose money or hold large positions.

**Known limitations.** The form of the effect is ours. The dealer is large. Orders beyond available shares or cash stay unfilled and are counted.

**Computational complexity.** O(companies) per day.

**Alternatives considered.** Brock and Hommes style market clearing [BROHOM98], which needs no dealer.

**Reason for selection.** Without a dealer that has a balance sheet, money would appear when prices move by formula.

**Modifications for the game.** The dealer pays capital above its aim to investors. When a company fails, its old shares become worthless and its new owners receive new ones.

**Pseudocode.** ```
fill orders up to available shares and cash; move cash the other way; check both totals
```

**Tests required.** Unit: nobody sells shares or spends cash they lack; damaged books are reported. Integration: M1, M10, M12.

## MKT-05: Household spending from share prices

**Simulation purpose.** Let share prices affect the real economy, without counting company profits twice.

**Original research.** Chodorow-Reich, Nenov and Simsek (2021) [CHORNEN21] for the size. Lettau and Ludvigson (2004) [LETLUD04] for lasting against passing changes. Carroll, Otsuka and Slacalek (2011) [CAROTS11] for speed.

**DOI or source.** [10.1257/aer.20200208](https://doi.org/10.1257/aer.20200208), summary and extract read. [10.1257/000282804322970805](https://doi.org/10.1257/000282804322970805), working paper version. [10.1111/j.1538-4616.2010.00365.x](https://doi.org/10.1111/j.1538-4616.2010.00365.x), working paper version.

**Equations.** `PUBLISHED` size: 3.2 cents a year for each dollar of share wealth. `PUBLISHED` speed: 0.71 of the reaction carries over each quarter. `ADAPTED` form:
```
lasting part  G = θ·(market price of all shares − company value of all shares)
felt part     X = X₋₁ + (1 − 0.71^(1/3))·(G − X₋₁)
extra spending per month = 0.032/12·X
θ = R/(R + δ),  δ = φ·μ·n·252
```
δ is how fast a gap closes in a year in MKT-01. A gain that fades at rate δ is worth θ of a lasting one at return R.

**Variables.** `X` share wealth that owners react to.

**Parameters and units.** 0.032 a year; 0.71 a quarter; θ 0.23, from R 6.1% and δ 20.4% measured in a trial world. `UNCALIBRATED`.

**Estimation.** Published values for the US. θ is worked out from the model, not estimated.

**Required data.** None.

**Initial and boundary conditions.** Starts at zero. Spending never falls below zero or above the household's deposits.

**Assumptions.** Shares belong to households in proportion to their deposits. Changes in company value reach owners as dividends, which are income. One more ringgit of lasting value adds about 2.8 sen of spending a year that way (dividend yield 7.3% times 0.386 of income).

**Empirical evidence.** Swedish households spend 39% to 60% of extra dividends and, among the richer groups, about 3% of extra capital gains [DIMAGG20]. US consumption hardly responds to passing changes in wealth [LETLUD04]. CHORNEN21 treats its price changes as lasting.

**Known limitations.** Households do not choose shares, and rich and poor react alike. A change in value caused by interest rates alone adds no spending.

**Computational complexity.** O(households) per month.

**Alternatives considered.** Reacting to all share wealth against a five-year average, the first version, which counted profits twice. Only slowing that reaction. No link, available as a switch.

**Reason for selection.** Removes the double count and brings the swings of household purchases back below those of output on trial worlds.

**Modifications for the game.** Shares are held through one common pool of investors.

**Pseudocode.** ```
measure the gap between price and value; let the lasting part build up slowly; adjust each household's plan in proportion to deposits
```

**Tests required.** Unit: a price fall lowers planned spending; no gap, no extra spending. Integration: H1, H2, M11, M13.

# Virtual economy, stage 4

Added 26 December 2026. Built in `research_prototype/capitalworld_sim/housing.py`. **Uncalibrated and not empirically validated.** Published values describe the United Kingdom, not Malaysia. They come from the settings file the authors of [CARRO22] publish with their code. No code was copied.

## HOU-05: Buying and selling homes

**Simulation purpose.** Let home prices come from households that buy, sell and wait.

**Original research.** Baptista and others (2016) [BAPTISTA16]; Carro and others (2022) [CARRO22].

**DOI or source.** [10.2139/ssrn.2850414](https://doi.org/10.2139/ssrn.2850414), read through a page reader. [10.1093/icc/dtac030](https://doi.org/10.1093/icc/dtac030), working paper version read in part, with the authors' [settings file](https://github.com/INET-Complexity/housing-model).

**Equations.** `PUBLISHED`:
```
wanted price     p = α·Y·(y/Y)^β·e^ε,   capped by the loan limits of HOU-06
expected growth  g = γ·(yearly growth over the past years) + c
buy, not rent    P = σ(θ·[rent·(1 + λ) − (yearly mortgage payments − p·g)])
owner lists home P = 1/(12·17) a month
asking price     usual price of the band × (1 + about 4%)
landlord buys    P(year) = σ(100·[leverage·(w·g + (1 − w)·rent yield) − loan cost])
several buyers   the price rises in steps of 7.5%, and a random buyer who can still pay wins
```
`ADAPTED`:
```
landlord's return is compared with the return expected on shares: subtract policy rate + 4.32%
a home unsold for 6 months has a 40% monthly chance of a price cut, instead of 7%
opening spread of home values = √((β·spread of log incomes)² + σ_ε²)
```

**Variables.** `y` yearly income; `Y` average income; `w` landlord's weight on growth; `σ()` logistic function.

**Parameters and units.** PUBLISHED: β 0.789; σ_ε 0.41; γ 0.44; c −0.007; λ 0.4; holding period 17 years; bid step 1.0746; cut size e^N(1.453, 0.707)%; landlord weights 0.1, 0.5, 0.9. ADAPTED: α 4.9 years; θ 30 per average income; growth looks back 4 years (source 2); 0.95 homes per household (source 0.86); 10 bands (source 48); landlords 10% of households; 70% owners at the start. `UNCALIBRATED`.

**Estimation.** α and θ were converted from pounds to average incomes. The cut rule and the look-back were chosen on trial worlds: the published values left homes unsold for years or gave booms far larger than in US data.

**Required data.** None.

**Initial and boundary conditions.** Opens after 240 months at 4.9 years of average income. The first 10 years are not measured.

**Assumptions.** A fixed number of homes. Homes differ only in quality band. Nobody builds, and nobody moves for work.

**Empirical evidence.** The source finds that booms and busts nearly vanish when expected growth is zero. This version is tested for the same.

**Known limitations.** No construction, no location, no agents' fees or stamp duty. Prices react more strongly to supply than the UK estimate of about 2% for each 1% of homes [GLEESON23].

**Computational complexity.** O(buyers × homes) a month.

**Alternatives considered.** Price equation HOU-01, kept as a benchmark; user cost; hedonic pricing.

**Reason for selection.** Prices, waiting times and booms come from decisions a player can understand.

**Modifications for the game.** Money amounts scale with this economy's incomes.

**Pseudocode.** ```
each month: some owners and landlords list; unsold homes may get cheaper; buyers bid; best homes first; price of each band updates
```

**Tests required.** `tests/test_housing.py`; R2 to R7, R9 and R10.

## HOU-06: Mortgages and home savings

**Simulation purpose.** Lend for homes with exact accounts, and let borrowers default.

**Original research.** Baptista and others (2016) [BAPTISTA16]; Carro and others (2022) [CARRO22]. Payment test: Bank of England rule of 2014. Losses and repossession: `ADAPTED`, the source has none.

**DOI or source.** [10.2139/ssrn.2850414](https://doi.org/10.2139/ssrn.2850414), read through a page reader. [10.1093/icc/dtac030](https://doi.org/10.1093/icc/dtac030), working paper version read in part, with the authors' [settings file](https://github.com/INET-Complexity/housing-model). [Bank of England, withdrawal of the affordability test](https://www.bankofengland.co.uk/paper/2022/withdrawal-of-the-fpcs-affordability-test-recommendation).

**Equations.** `PUBLISHED`:
```
monthly payment  D·i/(1 − (1 + i)^−n)
owner's loan     ≤ 90% of the price, ≤ 5.6 years of income, payments ≤ 40% of income
landlord's loan  ≤ 75% of the price, rent ≥ 1.2 × interest at 5% or more
```
`ACCOUNTING`:
```
deposits + home savings + bank equity = business loans + mortgages + public debt + issued money
```
`ADAPTED`:
```
payments must be affordable at 3 points above the mortgage rate
mortgage rate = policy rate + 1.5%;  savings rate = policy rate − 0.5%
personal crisis: 5% of households a year, 6 to 24 months, 80% of income, and 80% of money and savings at the start,
                 paid to other households
three missed payments: the owner tries to sell if the price clears the loan
twelve missed payments: the bank takes the home, sells it at 27% below the usual price, bears any loss and returns any surplus
interest on savings stays in savings
savings released each month = loan principal repaid + interest on savings + money put aside + cash paid for homes
```

**Variables.** `D` debt; `i` monthly rate; `n` months left.

**Parameters and units.** Term 300 months. Bank keeps 35% of the business-loan capital share against mortgages. Households without their own home put aside 10% of income until they hold 20% of the wanted price. All ADAPTED values are hypothetical.

**Estimation.** The release rule replaced a fixed release rate. In trials a slow rate caused mass unemployment and a fast one an overheated economy.

**Required data.** None.

**Initial and boundary conditions.** First mortgages are 60% of the price at random ages, matched by home savings and bank equity.

**Assumptions.** One bank. Variable rates for all. One loan per home.

**Empirical evidence.** None claimed.

**Known limitations.** **By construction, the home market moves spending money between households but adds almost none.** A home price boom therefore cannot cause a wider boom through spending. Arrears near the UK level come partly from settings chosen for that [GANNOE23, DYNELSI12, CAMGIGPAT11, UKFIN25]. A crisis does not stop anyone working. No Malaysian rules, such as the 70% limit on a third home loan, are included.

**Computational complexity.** O(homes) a month.

**Alternatives considered.** Separate housing wealth effect on spending, left out to avoid double counting until it has its own evidence and test.

**Reason for selection.** It keeps every ringgit traceable and the wider economy stable.

**Modifications for the game.** See ADAPTED above.

**Pseudocode.** ```
each month: rent; interest, then principal, from cash, then savings; interest on savings; savings release; repossessions
```

**Tests required.** Accounts checked every month to the smallest unit; R1, R3, R4, R9, R11, S1 to S6.

## HOU-07: Renting

**Simulation purpose.** Match households without their own home to empty homes.

**Original research.** Baptista and others (2016) [BAPTISTA16]; Carro and others (2022) [CARRO22].

**DOI or source.** [10.2139/ssrn.2850414](https://doi.org/10.2139/ssrn.2850414), read through a page reader. [10.1093/icc/dtac030](https://doi.org/10.1093/icc/dtac030), working paper version read in part, with the authors' [settings file](https://github.com/INET-Complexity/housing-model).

**Equations.** `PUBLISHED`:
```
wanted rent  μ·Y·(y/Y)^0.346
new rent     usual rent of the band × (1 + about 2%);  an empty home's rent falls 5% a month
lease        12 to 24 months
```
`ADAPTED`: rent is at most half of income; homes for sale can be let meanwhile; two unpaid months end a lease; households leave after 50 years on average, and another household inherits.

**Variables.** As above.

**Parameters and units.** μ 0.245 of average income, converted from pounds. Opening rent yield 5%.

**Estimation.** Converted, not estimated.

**Required data.** None.

**Initial and boundary conditions.** Homes not lived in by owners belong to landlords.

**Assumptions.** Tenants take the best home they can afford.

**Empirical evidence.** None claimed.

**Known limitations.** About 6% of households have no home of their own, because there are 95 homes for every 100 households. The model treats them as living with others. Rents hardly react to supply.

**Computational complexity.** O(tenants × homes) a month.

**Alternatives considered.** Fixed rent yield.

**Reason for selection.** Same source as HOU-05.

**Modifications for the game.** See ADAPTED.

**Pseudocode.** ```
end leases; cut rents of empty homes; tenants bid; best homes first
```

**Tests required.** `tests/test_housing.py`; R11.

# Virtual economy, stage 5

Added 26 December 2026. Built in `research_prototype/capitalworld_sim/banking.py` and `innovation.py`. **Uncalibrated and not empirically validated.**

## ECO-11: Several banks and contagion

**Simulation purpose.** Let banks fail and pass their losses to each other, so that crises can start, spread and be stopped.

**Original research.** Gai and Kapadia (2010) [GAIKAP10] for the network and the failure rule. Dosi and others (2015) [DOSI15] for clients, credit limits and rescues. James (1991) [JAMES91] for the cost of closing a bank.

**DOI or source.** [10.1098/rspa.2009.0410](https://doi.org/10.1098/rspa.2009.0410), working paper version read through a page reader. [10.1016/j.jedc.2014.11.014](https://doi.org/10.1016/j.jedc.2014.11.014), working paper version read in part. [10.1111/j.1540-6261.1991.tb04616.x](https://doi.org/10.1111/j.1540-6261.1991.tb04616.x), abstract only.

**Equations.** `PUBLISHED`:
```
bank i fails when   assets − deposits − loans from banks < 0                      [GAIKAP10], [DOSI15]
credit supply       TC = NW / (τ·(1 + β·bad debt share))                          [DOSI15], only its idea is used
rescued bank        must meet its capital requirement again                       [DOSI15]
closing a bank      costs 10% of its assets                                       [JAMES91]
```
`ACCOUNTING`, for each bank i:
```
business loans + home loans + public debt held + net loans to banks = deposits + savings + capital
the net loans to banks add up to zero over all banks
```
`ADAPTED`:
```
two-way loans  w_ij = w_ji = min(share_i, share_j) for linked banks, share_i = 0.25·outside assets_i / links_i
one-way loans  banks with spare deposits fund those that lack them, in proportion
loss passed on  min(shortfall, loans received from banks), shared in proportion to what each lent; the state pays the rest
state steps in  once banks with 35% of all bank assets have failed within a year, the state pays all further shortfalls
credit factor  health = min(1, capital / (half the capital target)) multiplies each client's loan limit
rescued bank   no loans for machines or homes for 3 months; payroll loans go on
state's stake  a rescued bank pays its rescue back before it pays its owners
taxes          do not rise while unemployment is above 10%
```

**Variables.** `NW` a bank's capital; `τ` capital requirement; `w_ij` loans from bank i to bank j.

**Parameters and units.** PUBLISHED: 20% of all bank assets are loans between banks; closing cost 10%. ADAPTED or hypothetical: 8 banks; Pareto shape 2 for the number of clients; 3 links on average; capital target 0.6 times the stage 4 rule, about 5% of all assets (GAIKAP10 uses 4%); 5% monthly chance that a refused firm changes bank; 3 months; 35% of bank assets; 10% unemployment. `UNCALIBRATED`.

**Estimation.** The capital level was chosen on trial worlds between 4% and 8%. At 4%, about one long world in five collapsed.

**Required data.** None.

**Initial and boundary conditions.** One bank until month 240. Capital is then split by loans, and targets move to the new level over 60 months.

**Assumptions.** Deposits are safe, so there are no bank runs. Clients keep their bank unless it refuses them. Banks set the same loan rates. The links are fixed.

**Empirical evidence.** Contagion is unlikely but can be wide when it happens [UPPER11]. Between 1970 and 2017 there were 151 systemic crises [LAEVAL20]. After 1971 the yearly chance was 4% in 14 rich countries, and output fell 7.9% against trend [SCHTAY12]. In financial recessions output troughs about 3% below its peak, against 1.5% in normal ones [JORSCHTAY13].

**Known limitations.** No fire sales of assets, no runs, no lending to share investors (MKT-02), no foreign banks. The test shock is far larger than what normally makes a bank fail here.

**Computational complexity.** O(banks²) a month.

**Alternatives considered.** One bank with a rescue floor, as in stage 4. A network with full loss of every loan, as in GAIKAP10, which would create or destroy value in exact accounts.

**Reason for selection.** Its rules are simple enough to show a player who owes what to whom.

**Modifications for the game.** 8 banks instead of 1,000. Loans between banks change every month with the banks' own balance sheets.

**Pseudocode.** ```
each month: banks pay each other interest; while any bank has negative capital: close it, charge the cost,
pass the shortfall to its lenders; then the state covers the rest, refills capital and becomes an owner
```

**Tests required.** `tests/test_banking.py`; T1, T4 to T9, T13, T14.

## ECO-10: Innovation and growth

**Simulation purpose.** Let long-run growth come from firms that pay for research.

**Original research.** Dosi, Fagiolo and Roventini (2010) [DOSI10].

**DOI or source.** [10.1016/j.jedc.2010.06.018](https://doi.org/10.1016/j.jedc.2010.06.018), working paper version read through a page reader.

**Equations.** `PUBLISHED`:
```
research budget     4% of last sales, half for new ideas, half for copying
chance of success   1 − exp(−ζ·research staff)
new idea            A' = A(1 + x), B' = B(1 + z),  x and z from Beta(3, 3) on [−15%, +15%]
copying             more likely from rivals with similar machines
kept or not         the machine with the lowest price + b·unit labour cost
wages               grow with average productivity
```
`ADAPTED`:
```
machine score       9 months × price + 9 months × wage / output per worker
shop's technology   average of A over the machines it owns, weighted by amount
work place          machines per worker grow with A, so output per machine stays the same
makers' pay         a maker with unfilled orders and pay below average raises pay, as after an unfilled vacancy
```

**Variables.** `A` output per worker of those who use the machine; `B` output per worker in making it; `ζ` success rate.

**Parameters and units.** PUBLISHED: 4%, one half, Beta(3, 3), ±15%, b = 3 quarters. `UNCALIBRATED`: ζ = 0.1 a month per researcher.

**Estimation.** **ζ was chosen so that growth lands near 2% a year.** The level of growth is therefore an input, not a finding. The source uses another scale for ζ.

**Required data.** None.

**Initial and boundary conditions.** Research starts in month 240 with equal machines.

**Assumptions.** Researchers are paid from the makers' cash, and the pay is shared by all households. Only machine makers do research. Copying is free of patents.

**Empirical evidence.** The source finds steady growth and realistic cycles. Labour productivity grew about 1.6% a year in the United States and the euro area from 1890 to the First World War [BERCETLEC16].

**Known limitations.** No new products or sectors, no education, and no link from crises to lost research beyond lower sales. Growth speeds up when research spending does, without the falling returns found in real data.

**Computational complexity.** O(makers²) a month.

**Alternatives considered.** A fixed trend, which cannot answer what research does. The full source model with a list of machine ages.

**Reason for selection.** It links research, investment, wages and jobs with rules a player can use.

**Modifications for the game.** One average technology per shop instead of a list of machine ages.

**Pseudocode.** ```
each month: makers pay for research; draw successes; keep the best machine; shops buy machines by price and
running cost; output per worker and all wages move with the technology in use
```

**Tests required.** `tests/test_banking.py`; T2, T3, T10, T11.

## Changes to earlier models in stage 5

- **Central bank (ECO-08):** output is divided by average productivity before the output gap is taken. Without this, growth would look like a boom.
- **Company value (MKT-03):** the discount rate is lowered by the average growth of the last ten years, at most 4%, and never below zero before the risk premium.
- **Machines (ECO-05):** the alternative profit-led investment rule adds the same growth to planned machines. The rule in use does not need it, because it follows actual machine use.
- **Machines (ECO-05), from 28 December 2026:** a sold-out shop with no free work place orders machines for one more worker. ADAPTED from [DOSI10], where firms expand when planned output exceeds what they can make. No new parameter.
```
wanted machines = (machines in use + one work place if sold out and full) / 0.85 · rate effect
```
  Before this, a shop with n workers could add one more only if n / 0.85 ≥ n + 1, so shops with fewer than six workers never grew.
- **Government, tested and switched off:** a debt-financed payment to every household when the policy rate is at zero and unemployment is above 10% (`support`, in average pay). Evidence is mixed: [MIYAMOTO18] find larger effects of public spending at the zero bound in Japan, [RAMZUB18] do not in long US data.
- With several banks and research switched off, every stage 4 result is unchanged.


# Stage 6: you as the player

Code: `capitalworld_sim/player.py`, `ledger.py`, and the investors' rules in `equity.py`. Tests: `tests/test_player.py`, `run_stage6.py`.

## PLY-01 The player's account and one-way link

**Simulation purpose.** Let copies of real income and bills change virtual cash, and nothing else.

**Original research.** None needed. This is ACCOUNTING, with three GAMEPLAY choices marked below.

**Equations.**
```
unit             u = average monthly pay in the economy when you join / RM3,000          (GAMEPLAY, fixed afterwards)
virtual cash     cash + owed = u · (real income − real bills) − money put into the economy + money received
low cash         bills above the cash at hand become "owed": no interest, no penalty, no forced sale. Later money clears it first
put off          d = min(payment due − cash, max(cash − owed + all real bills so far, 0))      (GAMEPLAY)
circulation      g = money the player took out − money put in − money already returned;  g / 12 a month goes to all households equally,
                 or, if negative, is taken from deposits in proportion, at most 10% a month                (ADAPTED)
```
`d` is the part of a home loan payment that you could have made if no real bill had ever arrived. It is paid for you and joins the money owed, so loans, homes and scores are the same with and without the bill.

**Variables.** All money is whole units of the economy's currency. One real sen is `u` units.

**Parameters and units.** RM3,000 a month as the reference pay: GAMEPLAY and hypothetical, not an estimate of Malaysian pay. It sets how far your money goes.

**Estimation and data.** None. Tests use invented events only. Real records were never read.

**Initial and boundary conditions.** You join after shares, homes and banks have opened. Cash is never negative. While money is owed, new purchases wait.

**Assumptions.** Money enters the economy only when you buy, and leaves when you are paid. Idle virtual cash earns no interest.

**What an event must carry.** ID, version, kind, amount in sen, refund reference, settled or not. The receiving side does not need the category or a description.

**Why money returns to circulation.** Rent and dividends paid to a player who never spends them drained the economy: in the first final run, 39 of 40 worlds of 85 years fell into mass unemployment. The rule stands for a state that borrows idle savings and spends them. The speed, 12 months, is hypothetical. It never changes the player's own cash.

**Known limitations.** Late payment is free for amounts put off because of real bills. A home loan can therefore not fail for a player with large real bills, even if they borrowed too much.

**Complexity.** One pass over past events when cash is short.

**Alternatives considered.** Excusing missed payments for 12 months after a bill: failed in practice, because large bills took longer to clear. Adding unpaid interest to the loan: changed the economy slightly, so scores differed.

**Pseudocode.** ```
event arrives: skip if pending or an old version; undo the earlier version; add the new amount; note any shortfall as owed
```

**Tests required.** Y1 to Y4.

## PLY-02 Trading shares, owning homes, running a business

**Simulation purpose.** Give the player the same markets as everyone else.

**Original research.** Control premium: Dyck and Zingales (2004) [DYCZIN04]. Price effect of orders: MKT-02. Home loans: HOU-02.

**Equations.**
```
share order      price effect m = 5 · shares traded / shares in the company · strain of the dealer        (as MKT-02)
                 paid = number · price · exp(m / 2),  fee = 0.5% of the value                              (fee UNCALIBRATED)
control          just over half the shares, at the market price · 1.14                                     (PUBLISHED average)
home             price = max(asking price, usual price of its quality);  loan ≤ the landlords' limit        (ADAPTED)
                 at most 1% of all homes, about 10 here                                                     (GAMEPLAY)
business         price = your markup · unit cost;  pay = your level · average pay;  staff, machines and payout as you set them
```
Any decision you leave open follows the rule every other shop uses. An owner with half the shares or less loses control. If the company fails, the stake is lost and nothing else.

**Parameters and units.** PUBLISHED: 14%, the mean of 412 control sales in 39 countries, range −4% to 65%. `UNCALIBRATED`: 0.5% trading cost. A company that replaces a failed one can be bought after 12 months of its own accounts (ADAPTED).

**Assumptions.** The player's orders fill at once if the dealer has the shares. No short selling and no loans to buy shares.

**Empirical evidence.** Owners of private companies do not earn more than holders of public shares, although their wealth is concentrated [MOSVIS02]. So a business should not be an easy win.

**Known limitations.** Homes have no upkeep, tax or agent fee, so letting looks better than it should, all else equal. Net returns on homes in 16 rich countries were about 7% a year after inflation [JORDA17]. You cannot start a company from nothing.

**Alternatives considered.** Buying a whole company; starting a new shop. Both need rules for raising money that the economy does not have yet.

**Pseudocode.** ```
your orders → month runs → dividends, rent and loan payments → holdings revalued → books checked to the last unit
```

**Tests required.** Y2, Y5 to Y9, Y11.

## PLY-03 The score

**Simulation purpose.** Judge investment choices, not real income or spending.

**Original research.** Time-weighted return as in the Global Investment Performance Standards [GIPS20], already used in PRT-01.

**Equations.**
```
month's return   r = (dividends + rent + price changes − trading costs) / (value of holdings at the start + purchases)
score            Π(1 + r) − 1, shown next to the whole listed market and an equal split of all shares
```
Cash is left out, so pay and bills cannot move the score. The cost of loans is shown as its own line.

**Known limitations.** The score ignores how much was invested, so a tiny holding can score well. Show the amount beside it. It leaves out loan costs, so borrowing never improves the score. Virtual net worth is shown but never ranked.

**Tests required.** Y3.

## PLY-04 Scenarios

**Simulation purpose.** Change one cause and let prices, jobs and output follow.

| Scenario | The cause that changes | Standard size, all hypothetical |
|---|---|---|
| Dearer money | Central bank rate, which then follows its rule again | +2 points |
| Supply loss | Output per worker | −10% for 24 months |
| Bank loss | Capital of the largest bank, plus part of its assets | all capital and 10% of assets |
| Wary investors | Return that investors ask for | +2 points for 24 months |
| Money handed out | Deposits of all households | +10% |
| Faster ideas | Success rate of research | 3 times for 24 months. **UNVALIDATED** as a picture of a real breakthrough |

**Tests required.** Y10, and that every account still balances.

## PLY-05 Customers compare the price of a shop you run

**Purpose.** A shop that asks far more than others must lose customers.

**Research.** Hottman, Redding and Weinstein (2016) [HOTTMAN16], demand with a constant elasticity of substitution (CES). DellaVigna and Gentzkow (2019) [DELLAV19] as a check on size.

**Equation.** PUBLISHED form: with equal appeal, the quantity bought from firm `i` is in proportion to `p_i^(−σ)`. ADAPTED use: when a household knows a shop that the player runs, on each trading day it goes to a seller `i` with a chance in proportion to
```
w_i = (usual / p_i)^σ   for a shop the player runs
w_i = 1                 for every other shop
```
`usual` is the average price of the other shops that the household knows. `σ = 3.65`, the average between firms for 12 product groups in [HOTTMAN16]. If that shop is out of stock, the household tries another by the same weights.

**Assumptions and limits.** Only shops run by the player are compared in this way. Applying it to every shop raised unemployment in trials, so it was rejected. The published size is for US consumer goods, UNCALIBRATED for this economy. The slower monthly search for cheaper shops (ECO rules) works on top, so the total reaction is stronger than `σ` alone.

**Alternatives.** Every shop compared (rejected, see VALIDATION_REPORT.md), a price limit for the player (rejected, arbitrary).

**Cost.** One weight per known seller a day, only while the player runs a shop.

**Tests required.** P1 to P5.

## Change to MKT-03: investors learn from company records

**Why.** Practice players who bought the cheapest shares won in every world. Investors let all profit differences fade at one speed and judged the risk of failure from debt alone.

**Rule (ADAPTED).** Once a year investors look at 15 years of accounts and learn, by weighted least squares, how much of a company's profit gap to the average is left within a year (`n`) and four to five years on (`l`), from its last month, quarter, year and up to five years. By logistic regression they learn the chance of failure within a year (`q`) and in later years (`q'`).
```
value = average profit · [ (1 + l) / (r + q') + (n − l) / (1 + r + q' − persistence) ] · (1 − max(q − q', 0))
```
`r` is the real rate less expected growth plus the risk premium. Each month they move only part of the way to a new estimate. The part is the one that would have come closest to their estimates a year later. The level of the whole market follows at once.

**Evidence.** Fama and French (2000) [FAMFRE00] find that profitability returns to the average by about 38% a year. The learning rule itself is our own and **UNVALIDATED** as a description of real investors.

**Effect on earlier stages.** Off by default in stages 3 to 5, so their results can be repeated. On from stage 6.
