"""Stage 2 tests. Pass marks are in docs/research/VALIDATION_REPORT.md and were fixed first.

python run_stage2.py [part ...]   parts: cycles debt switches policy rules extreme long map
Results are merged into results_stage2_repaired.json.
"""

import copy
import json
import os
import sys
import warnings
from multiprocessing import Pool

import numpy as np
from scipy.sparse import diags, eye
from scipy.sparse.linalg import spsolve

from capitalworld_sim.credit import CreditEconomy, CreditParams

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_stage2_repaired.json")
WARM = 240


def world(job):
    kw, seed, months = job
    try:
        e = CreditEconomy(CreditParams(**kw), seed).run(WARM)
        quarter = np.zeros((2, 2))                  # firms and failures: low debt, high debt
        for _ in range(months):
            debt = e.leverage[:e.shops].copy()
            e.step()
            low, high = np.quantile(debt, (0.25, 0.75))
            broke = e.seen[-1][1][:e.shops]
            for i, group in enumerate((debt <= low, debt >= high)):
                quarter[i] += group.sum(), broke[group].sum()
    except (ArithmeticError, ValueError, OverflowError, np.linalg.LinAlgError) as error:
        return {"error": repr(error)}
    out = {c: e.series(c)[WARM:] for c in e.COLUMNS}
    out["fail_by_debt"] = quarter[:, 1] / quarter[:, 0]
    return out


def trend_free(x, smooth=1600):
    x = np.asarray(x, float)
    n = x.size
    d = diags([1.0, -2.0, 1.0], [0, 1, 2], shape=(n - 2, n))
    return x - spsolve((eye(n) + smooth * d.T @ d).tocsc(), x)


def cycle(w):
    q = {c: w[c].reshape(-1, 3).mean(axis=1) for c in w if c != "fail_by_debt"}
    log = lambda x: trend_free(np.log(np.maximum(x, 1.0)))
    y, i, c = log(q["output"] + q["machine_output"]), log(q["investment"]), log(q["sold"])
    f = q["failures"]
    link = lambda a, b: float(np.corrcoef(a, b)[0, 1]) if a.std() and b.std() else np.nan
    return {"output_swing_pct": 100 * y.std(), "investment_ratio": i.std() / y.std(), "consumption_ratio": c.std() / y.std(),
            "persistence": link(y[1:], y[:-1]), "failures_link": link(f, y),
            "unemployment_link": link(trend_free(q["unemployment"]), y), "loans_link": link(log(q["loans"]), y),
            "shop_failures_growth_link": link(q["shop_failures"][1:], np.diff(np.log(q["output"] + q["machine_output"])))}


def inflation(w):
    p = w["price"]
    return 100 * (np.log(p[-1] / p[0]) / (p.size - 1) * 12)


def many(pool, seeds, months, **kw):
    return pool.map(world, [(kw, s, months) for s in seeds], chunksize=1)


def summary(worlds):
    ok = [w for w in worlds if "error" not in w]
    good = [w["unemployment"].max() <= 0.2 and -2 <= inflation(w) <= 6 for w in ok]
    mean = lambda f: float(np.mean([f(w) for w in ok])) if ok else None
    return {"errors": [w["error"] for w in worlds if "error" in w], "stable": sum(good) / len(worlds),
            "unemployment": mean(lambda w: w["unemployment"].mean()),
            "peak": max((float(w["unemployment"].max()) for w in ok), default=None),
            "inflation": mean(inflation), "unmet": mean(lambda w: w["unmet"].mean()),
            "failures_pct_year": mean(lambda w: 1200 * w["failures"].mean() / 110),
            "shop_failures_pct_year": mean(lambda w: 1200 * w["shop_failures"].mean() / 100)}


def interval(values):
    v = np.asarray(values, float)
    half = 1.96 * v.std(ddof=1) / np.sqrt(v.size)
    return [round(float(v.mean() + s * half), 4) for s in (-1, 0, 1)]


def cycles(pool):
    w = many(pool, range(57000, 57040), 600)
    c = [cycle(x) for x in w if "error" not in x]
    col = lambda k: np.array([x[k] for x in c])
    fail = np.array([x["fail_by_debt"] for x in w])
    infl = np.array([inflation(x) for x in w])
    return summary(w) | {
        "E8a_monthly_failure_low_high_debt": fail.mean(axis=0).tolist(),
        "E10a_worlds": float(((col("investment_ratio") > 1) & (col("consumption_ratio") < 1)).mean()),
        "E11_worst_month_below_20pct": float(np.mean([x["failures"].max() < 22 for x in w])),
        "P2_worlds": float(((infl > 0) & (infl < 4)).mean()),
        "intervals": {k: interval(col(k)) for k in c[0]}}


def debt(pool):
    return {f"min_worth={v}": summary(many(pool, range(57100, 57110), 480, min_worth=v)) for v in (0.4, 0.2, 0.1)}


def switches(pool):
    out = {}
    for name, kw in {"all on": {}, "no lending": dict(credit=False), "no benefits": dict(benefit=0.0),
                     "fixed rate": dict(fixed_rate=0.04), "shops alike": dict(skill_spread=0.0)}.items():
        w = many(pool, range(57200, 57208), 480, **kw)
        ok = [x for x in w if "error" not in x]
        out[name] = summary(w) | {"loans": float(np.mean([x["loans"].mean() for x in ok])),
                                  "machines": float(np.mean([x["machines"].mean() for x in ok])),
                                  "rate_range": float(max(np.ptp(x["policy_rate"]) for x in ok)),
                                  "output_swing_pct": float(np.mean([cycle(x)["output_swing_pct"] for x in ok]))}
    return out


def twin(seed):
    base = CreditEconomy(seed=seed).run(WARM)
    other = copy.deepcopy(base)
    other.policy += 0.01
    base.run(36), other.run(36)
    total = lambda e, *names: sum(e.series(c)[WARM:].sum() for c in names)
    return [100 * np.log(total(other, *n) / total(base, *n)) for n in (("investment",), ("output", "machine_output"), ("price",))]


def policy(pool):
    d = np.array(pool.map(twin, range(57300, 57360), chunksize=1))
    return {"P1_" + k + "_pct": interval(d[:, i]) for i, k in enumerate(("investment", "output", "price"))}


def rules(pool):
    share = dict(spending_rule="assenza", wealth_share=0.05 / 3)
    options = {"chosen": {}, "assenza price": dict(price_rule="assenza"), "caiani price": dict(price_rule="caiani"), "assenza spending": share,
               "assenza both": share | dict(price_rule="assenza")}
    return {k: summary(many(pool, range(57400, 57408), 600, **kw)) for k, kw in options.items()}


def extreme(job):
    name, seed = job
    e = CreditEconomy(seed=seed).run(120)
    books = e.accounts
    if name == "deposits to a tenth":
        cut_h, cut_f = books.households * 9 // 10, books.firms * 9 // 10
        books.post("test shock", -cut_h, -cut_f, issued=-int(cut_h.sum() + cut_f.sum()))
    if name == "bank capital gone":
        books.post("test shock", equity=-books.equity, issued=-books.equity)
    if name == "output halved":
        e.output, e.base_output = e.output // 2, e.base_output // 2
    if name == "policy rate 20%":
        e.policy = 0.2
    if name == "90% out of work":
        e.employer[e.rng.random(e.p.households) < 0.9] = -1
    before = e.series("price")[-1]
    try:
        e.run(120)
    except (ArithmeticError, OverflowError, np.linalg.LinAlgError) as error:
        return {"error": repr(error)}
    u = e.series("unemployment")[120:]
    keep = [i for i, c in enumerate(e.COLUMNS) if c != "loan_rate"]
    return {"finite": bool(np.isfinite(np.array(e.history)[:, keep]).all()), "peak": float(u.max()), "last_year": float(u[-12:].mean()),
            "price_level": float(e.series("price")[-1] / before), "worst_month_failures": float(e.series("failures")[120:].max()),
            "rescue": float(e.series("bailout")[120:].sum())}


def extremes(pool):
    names = ("deposits to a tenth", "bank capital gone", "output halved", "policy rate 20%", "90% out of work")
    got = pool.map(extreme, [(n, s) for n in names for s in range(57500, 57504)], chunksize=1)
    out = {}
    for i, n in enumerate(names):
        g = got[4 * i:4 * i + 4]
        out[n] = [x["error"] for x in g if "error" in x] or {k: float(np.mean([x[k] for x in g])) for k in g[0]}
    return out


def long(pool):
    return summary(many(pool, range(58000, 58100), 1200))


RANGES = {
    "debt_months": (1.5, 4.0), "machine_months": (6.0, 14.0), "wear": (0.012, 0.022), "target_use": (0.75, 0.95),
    "invest_chance": (0.2, 0.5), "adjust": (0.25, 1.0), "min_worth": (0.0, 0.3), "repay": (0.01, 0.03), "loan_markup": (1.0, 1.6), "risk_limit": (0.0005, 0.01),
    "bank_capital": (0.08, 0.3), "resale": (0.25, 0.75), "benefit": (0.2, 0.6), "debt_correction": (0.0005, 0.005), "tax_memory": (36.0, 240.0),
    "on_inflation": (1.1, 2.5), "rate_response": (0.0, 1.0), "income_share": (0.33, 0.45), "wealth_share": (0.07, 0.1),
    "wage_patience": (18, 48), "layoffs": (0.0, 0.5), "skill_spread": (0.0, 0.3), "skill_memory": (0.6, 0.9),
}


def region(pool):
    jobs = [(k, v) for k, pair in RANGES.items() for v in pair]
    got = pool.map(world, [({k: v}, s, 480) for k, v in jobs for s in range(58200, 58204)], chunksize=1)
    return {f"{k}={v}": summary(got[4 * i:4 * i + 4]) for i, (k, v) in enumerate(jobs)}


PARTS = {"cycles": cycles, "debt": debt, "switches": switches, "policy": policy, "rules": rules, "extreme": extremes,
         "long": long, "map": region}

if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    chosen = sys.argv[1:] or list(PARTS)
    with Pool(min(4, os.cpu_count() or 1)) as workers:
        for part in chosen:
            result = PARTS[part](workers)
            saved = json.load(open(OUT)) if os.path.exists(OUT) else {}
            saved[part] = json.loads(json.dumps(result))
            json.dump(saved, open(OUT, "w"), indent=1)
            print(part, json.dumps(result), flush=True)
