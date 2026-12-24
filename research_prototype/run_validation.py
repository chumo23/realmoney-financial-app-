"""Tests that need no real prices. All parameters are made-up test values."""

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.stats import kurtosis
from scipy.stats import t as student

import capitalworld_sim
from capitalworld_sim import allocation, market, performance, projection, risk

TEST = dict(premium=0.0002, alpha=0.03, gamma=0.09, beta=0.90, long_run_var=0.01**2, nu=7.0)
TRUE = np.array([TEST["alpha"], TEST["gamma"], TEST["beta"], TEST["nu"]])


def recover(seed):
    r, _ = market.simulate(market.MarketParams(**TEST), 5000, 1, seed)
    f = market.fit(r[:, 0])
    return f["estimate"], f["stderr"], f["converged"]


def parameter_recovery(pool, runs=200):
    out = list(pool.map(recover, range(1000, 1000 + runs), chunksize=5))
    est, err = np.array([o[0] for o in out]), np.array([o[1] for o in out])
    inside = np.abs(est - TRUE) <= 1.96 * err
    return {
        "runs": runs, "days_each": 5000, "converged": sum(o[2] for o in out),
        "missing_errors": int(np.isnan(err).any(axis=1).sum()),
        "coverage": dict(zip(["alpha", "gamma", "beta", "nu"], inside.mean(axis=0).tolist())),
        "mean_estimate": est.mean(axis=0).tolist(), "true": TRUE.tolist(),
    }


def autocorr(x, lag):
    x = x - x.mean(axis=0)
    return float(((x[lag:] * x[:-lag]).mean(axis=0) / (x * x).mean(axis=0)).mean())


def stylised_facts():
    r, _ = market.simulate(market.MarketParams(**TEST), 5000, 200, 11)
    g = np.random.default_rng(12).normal(TEST["premium"], 0.01, r.shape)
    def describe(x):
        shock = x - x.mean(axis=0)
        after_fall = np.mean(np.abs(shock[1:])[shock[:-1] < -0.01])
        after_rise = np.mean(np.abs(shock[1:])[shock[:-1] > 0.01])
        monthly = np.add.reduceat(x, np.arange(0, 4998, 21), axis=0)
        return {
            "daily_excess_kurtosis_median": float(np.median(kurtosis(x, axis=0))),
            "monthly_excess_kurtosis_median": float(np.median(kurtosis(monthly, axis=0))),
            "return_autocorr_lag1": autocorr(x, 1),
            "size_autocorr": {k: autocorr(np.abs(x), k) for k in (1, 20, 100)},
            "move_after_fall_vs_rise": float(after_fall / after_rise),
        }
    return {"FIN-01": describe(r), "GBM": describe(g)}


def risk_backtest():
    r, h = market.simulate(market.MarketParams(**TEST), 2000, 400, 21)
    q = student.ppf(0.05, 7) * np.sqrt(5 / 7)
    right = r < TEST["premium"] + q * np.sqrt(h)
    fixed = r < np.quantile(r, 0.05)
    def rejected(b):
        tests = [risk.breach_tests(b[:, j], 0.05) for j in range(b.shape[1])]
        return {k: float(np.mean([t[k] < 0.05 for t in tests]))
                for k in ("coverage_p", "independence_p", "joint_p")}
    return {"correct_model_rejected": rejected(right), "constant_volatility_rejected": rejected(fixed)}


def projection_worlds(task):
    """Hits for one batch of worlds: does the 90% range contain what then happened?"""
    seed, worlds = task
    r, _ = market.simulate(market.MarketParams(**TEST), 720 * 21, worlds, seed)
    monthly = np.exp(np.log1p(r).reshape(720, 21, worlds).sum(axis=1)) - 1
    hits = {}
    for w in range(worlds):
        for years in (15, 30):
            history = monthly[360 - years * 12:360, w]
            for block in (6, 24):
                for ahead in (10, 30):
                    actual = np.prod(1 + monthly[360:360 + ahead * 12, w])
                    for known in (False, True):
                        wealth = projection.project_wealth(
                            history, 1, 0, ahead * 12, 1000, block, [seed, w], known)
                        low, high = np.percentile(wealth, [5, 95])
                        name = f"history {years}y, block {block}m, ahead {ahead}y"
                        hits.setdefault((name, known), []).append((low <= actual <= high, actual < low))
    return hits


def projection_coverage(pool, first_seed=9001, batches=60, worlds=40):
    merged = {}
    for part in pool.map(projection_worlds, [(first_seed + i, worlds) for i in range(batches)]):
        for key, values in part.items():
            merged.setdefault(key, []).extend(values)
    return {name: {"worlds": len(v), "inside_90_range": float(np.mean(v, axis=0)[0]),
                   "below_range": float(np.mean(v, axis=0)[1]),
                   "inside_if_average_treated_as_known": float(np.mean(merged[name, True], axis=0)[0])}
            for (name, known), v in merged.items() if not known}


def allocation_contest(worlds=200, assets=10, window=120):
    """Everything is known here, so the true quality of each choice can be measured."""
    rng = np.random.default_rng(41)
    wins, true_sharpe = 0, {"equal": [], "optimised": [], "best_possible": []}
    for _ in range(worlds):
        beta = rng.uniform(0.6, 1.4, assets)
        mu = 0.005 * beta
        cov = np.outer(beta, beta) * 0.04**2 + np.diag(rng.uniform(0.05, 0.10, assets) ** 2)
        x = rng.multivariate_normal(mu, cov, window)
        shrunk, _ = allocation.shrink_covariance(x)
        sample_mean = x.mean(axis=0)
        w = allocation.mean_variance(shrunk, sample_mean, (sample_mean.mean() + sample_mean.max()) / 2)
        best = max((allocation.mean_variance(cov, mu, m) for m in np.linspace(mu.min(), mu.max(), 9)),
                   key=lambda v: v @ mu / np.sqrt(v @ cov @ v))
        def sharpe(v):
            return float(v @ mu / np.sqrt(v @ cov @ v) * np.sqrt(12))
        equal = sharpe(np.full(assets, 1 / assets))
        true_sharpe["equal"].append(equal)
        true_sharpe["optimised"].append(sharpe(w))
        true_sharpe["best_possible"].append(sharpe(best))
        wins += sharpe(w) > equal
    return {"optimised_beats_equal": wins / worlds,
            "average_true_sharpe": {k: float(np.mean(v)) for k, v in true_sharpe.items()}}


def sensitivity():
    out = {}
    for name, change in {
        "test values": {}, "less persistent": {"beta": 0.80}, "very persistent": {"beta": 0.92},
        "no asymmetry": {"gamma": 0.0, "beta": 0.945}, "thinner tails": {"nu": 30.0},
        "zero premium": {"premium": 0.0},
    }.items():
        r, _ = market.simulate(market.MarketParams(**{**TEST, **change}), 2520, 4000, 51)
        index = np.cumprod(1 + r, axis=0)
        falls = 1 - index / np.maximum.accumulate(np.maximum(index, 1), axis=0)
        year = index[251] - 1
        out[name] = {"one_year_5th_percentile": float(np.percentile(year, 5)),
                     "ten_year_worst_fall_median": float(np.median(falls.max(axis=0))),
                     "ten_year_worst_fall_95th": float(np.percentile(falls.max(axis=0), 95))}
    return out


def extreme_starts():
    out = {}
    for times in (4, 25, 100):
        name = f"starting volatility x{int(times**0.5)}"
        try:
            r, h = market.simulate(market.MarketParams(**TEST), 504, 4000, 61, start_var=times * 1e-4)
        except RuntimeError as problem:
            out[name] = {"refused_by_safety_limit": str(problem)}
            continue
        out[name] = {
            "finite": bool(np.isfinite(r).all()), "above_minus_100pct": bool((r > -1).all()),
            "average_variance_ratio_after_2y": float(h[-1].mean() / 1e-4)}
    return out


if __name__ == "__main__":
    started = time.time()
    with ProcessPoolExecutor(3) as pool:
        jobs = {n: pool.submit(f) for n, f in {
            "stylised_facts": stylised_facts, "risk_backtest": risk_backtest,
            "allocation_contest": allocation_contest,
            "sensitivity": sensitivity, "extreme_starts": extreme_starts}.items()}
        results = {"version": capitalworld_sim.__version__, "python": sys.version.split()[0],
                   "numpy": np.__version__, "test_values": TEST,
                   "parameter_recovery": parameter_recovery(pool),
                   "projection_coverage": projection_coverage(pool)}
        results.update({n: j.result() for n, j in jobs.items()})
    results["seconds"] = round(time.time() - started, 1)
    with open("results.json", "w") as f:
        json.dump(results, f, indent=1)
    print(json.dumps(results, indent=1))
