"""Stage 4 tests. Pass marks are in docs/research/VALIDATION_REPORT.md and were fixed first.

python run_stage4.py [--trial] [part ...]   parts: homes causes extreme long map
Results are merged into results_stage4_repaired.json. --trial uses other seeds and a separate file.
"""

import json
import os
import sys
import warnings
from multiprocessing import Pool

import numpy as np

from capitalworld_sim.equity import EquityParams, ShareEconomy
from capitalworld_sim.housing import HousingEconomy, HousingParams
from run_stage2 import cycle

TRIAL = "--trial" in sys.argv
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trial_stage4.json" if TRIAL else "results_stage4_repaired.json")
BASE = 96000 if TRIAL else 75000
OPEN, SETTLE = 240, 120              # months before homes open, and before anything is measured
FAIL = (ArithmeticError, ValueError, OverflowError, np.linalg.LinAlgError, IndexError)


def fade(x, lag):
    x = x - x.mean()
    return float((x[lag:] * x[:-lag]).mean() / x.var())


def link(a, b):
    return float(np.corrcoef(a, b)[0, 1]) if a.std() and b.std() else np.nan


def facts(e):
    col = lambda c: e.series(c)[OPEN + SETTLE:]
    w = {c: col(c) for c in ("output", "machine_output", "investment", "sold", "failures", "unemployment", "loans", "shop_failures")}
    price, u = col("price"), w["unemployment"]
    infl = 1200 * float(np.log(price[-1] / price[0]) / (price.size - 1))
    out = {"most_unemployment": float(u.max()), "unemployment": float(u.mean()), "inflation": infl,
           "stable": bool(u.max() <= 0.2 and -2 <= infl <= 6)}
    out |= {k: v for k, v in cycle(w).items() if k in ("output_swing_pct", "investment_ratio", "consumption_ratio")}
    if not e.homes_ready:
        return out
    N = e.owner.size
    real = np.log(col("home_price") / price)[::12]
    d, three, five = np.diff(real), real[3:] - real[:-3], real[5:] - real[:-5]
    y = np.log(w["output"][: w["output"].size // 12 * 12].reshape(-1, 12).mean(axis=1))
    years = col("home_price").size / 12
    mean = lambda c: float(np.nanmean(col(c)))
    return out | {
        "price_to_income": float((col("home_price") * e.p.first_price * e.base_income / col("home_income")).mean()),
        "yearly_swing": float(d.std()), "momentum": fade(d, 1), "three_year_swing": float(three.std()),
        "five_year_link": link(five[:-5], five[5:]), "level": float(np.log(col("home_price") / col("home_income")).mean()),
        "yearly_sales": 12 * mean("home_sales") / N, "months_listed": mean("months_listed"), "own": mean("owner_share"),
        "rent": mean("renter_share"), "without_home": 1 - mean("owner_share") - mean("renter_share"), "empty": mean("empty_homes"),
        "rent_yield": float((col("home_rent") / col("home_price")).mean() * e.p.first_yield), "mortgages": mean("mortgages"),
        "savings": mean("home_savings"), "arrears_pct": 100 * mean("arrears"), "taken_per_1000_homes": 1000 * col("taken_homes").sum() / N / years,
        "losses_pct_income": 100 * float(col("home_losses").sum()) / years, "ltv": mean("new_ltv"), "lti": mean("new_lti"),
        "output_link": link(d[: y.size - 1], np.diff(y)[: d.size]),
        "rent_level": float(np.log(col("home_rent") / col("home_income")).mean())}


def one(job):
    seed, months, kw = job
    try:
        return facts(HousingEconomy(HousingParams(**kw), seed).run(OPEN + SETTLE + months))
    except FAIL as error:
        return {"error": repr(error), "stable": False}


def interval(values):
    v = np.asarray(values, float)
    v = v[np.isfinite(v)]
    if v.size < 2:
        return None
    half = 1.96 * v.std(ddof=1) / np.sqrt(v.size)
    return [round(float(v.mean() + s * half), 4) for s in (-1, 0, 1)]


def cases(pool, variants, seeds, months):
    jobs = [(s, months, kw) for kw in variants.values() for s in seeds]
    rows, n = pool.map(one, jobs, chunksize=1), len(seeds)
    return {name: rows[i * n:(i + 1) * n] for i, name in enumerate(variants)}


def summary(rows):
    ok = [r for r in rows if "error" not in r]
    return {"worlds": len(rows), "stable": sum(r["stable"] for r in rows), "errors": [r["error"] for r in rows if "error" in r],
            **({k: interval([r[k] for r in ok]) for k in ok[0] if k != "stable"} if ok else {})}


def homes(pool):
    rows = cases(pool, {"base": {}}, range(BASE, BASE + (8 if TRIAL else 40)), 480)["base"]
    return summary(rows) | {"rows": rows}


NO_TREND = dict(trend_weight=0.0, trend_base=0.0)
CAUSES = {"base": {}, "no expectations": NO_TREND, "5% more homes": dict(homes=0.9975), "loans at most 3 years of income": dict(max_lti=3.0),
          "half the landlords": dict(landlords=0.05), "twice the landlords": dict(landlords=0.2),
          "no expectations, 5% more homes": NO_TREND | dict(homes=0.9975), "no expectations, rate +1": NO_TREND | dict(home_margin=0.025),
          "rate +1": dict(home_margin=0.025), "no crises": dict(crisis=0.0), "deposit at least 30%": dict(max_ltv=0.7)}


def causes(pool):
    got = cases(pool, CAUSES, range(BASE + 100, BASE + (104 if TRIAL else 124)), 240)
    out = {}
    for name, rows in got.items():
        base = got["no expectations" if name.startswith("no expectations,") else "base"]
        both = [(a, b) for a, b in zip(rows, base) if "error" not in a and "error" not in b]
        out[name] = summary(rows) | {
            "price_change_pct": interval([100 * (a["level"] - b["level"]) for a, b in both]),
            "rent_change_pct": interval([100 * (a["rent_level"] - b["rent_level"]) for a, b in both]),
            "arrears_change": interval([a["arrears_pct"] - b["arrears_pct"] for a, b in both]),
            "taken_change": interval([a["taken_per_1000_homes"] - b["taken_per_1000_homes"] for a, b in both]),
            "swing_change": interval([a["yearly_swing"] - b["yearly_swing"] for a, b in both])}
    return out


def apart(job):
    """Homes switched off must leave stage 3 exactly as it was, and opening them must not change the past."""
    off, on = (HousingEconomy(HousingParams(homes_open=m), job).run(300) for m in (9999, OPEN))
    old = ShareEconomy(EquityParams(), job).run(300)
    same = lambda a, b, n: all(np.array_equal(a.series(c)[:n], b.series(c)[:n], equal_nan=True) for c in ShareEconomy.COLUMNS)
    return same(off, old, 300) and same(on, old, OPEN - 1)


def accounts(pool):
    return pool.map(apart, range(BASE + 200, BASE + (204 if TRIAL else 208)), chunksize=1)


def extreme(job):
    name, seed = job
    kw = dict(max_ltv=0.95, first_debt=0.9) if name.endswith("risky loans") else {}
    try:
        e = HousingEconomy(HousingParams(**kw), seed).run(OPEN + 60)
        if name.startswith("home prices halved"):
            e.levels_now *= 0.5
            e.ask //= 2
        if name == "policy rate 20%":
            e.policy = 0.2
        if name == "half of deposits gone":
            h, f = e.accounts.households // 2, e.accounts.firms // 2
            e.accounts.post("test shock", -h, -f, issued=-int(h.sum() + f.sum()))
        if name == "landlords all sell":
            e.landlord[:] = False
        if name == "home prices five times":
            e.levels_now *= 5.0
        before = float(np.sum(e.series("home_losses")[-60:]))
        e.run(120)
    except FAIL as error:
        return {"error": repr(error)}
    c = lambda n: e.series(n)[-120:]
    names = ("home_price", "home_rent", "mortgages", "home_savings", "unemployment")
    return {"finite": bool(np.isfinite([c(n) for n in names]).all()), "largest_month_pct": 100 * float(np.abs(np.diff(np.log(c("home_price")))).max()),
            "unemployment_peak": float(c("unemployment").max()), "unemployment_last_year": float(c("unemployment")[-12:].mean()),
            "price_after_10_years": float(c("home_price")[-1] / c("home_price")[0]), "taken": float(c("taken_homes").sum()),
            "losses_pct_income": 100 * float(c("home_losses").sum()), "losses_5_years_before": 100 * before, "most_arrears_pct": 100 * float(c("arrears").max())}


def extremes(pool):
    names = ("no shock", "no shock, risky loans", "home prices halved", "home prices halved, risky loans", "home prices five times", "policy rate 20%", "half of deposits gone", "landlords all sell")
    got = pool.map(extreme, [(n, s) for n in names for s in range(BASE + 300, BASE + 304)], chunksize=1)
    out = {}
    for i, n in enumerate(names):
        g = got[4 * i:4 * i + 4]
        out[n] = [x["error"] for x in g if "error" in x] or {k: float((max if k == "largest_month_pct" else np.mean)([x[k] for x in g])) for k in g[0]}
    return out


RANGES = {"homes": (0.86, 1.02), "wish_scale": (3.5, 6.5), "trend_weight": (0.0, 0.9), "trend_years": (2, 6), "hurry_after": (3, 24), "hurry_chance": (0.1, 1.0), "choice": (10.0, 100.0),
          "hold_years": (8.0, 30.0), "cut_chance": (0.035, 0.14), "memory": (0.25, 0.9), "rent_scale": (0.18, 0.33), "rent_cut": (0.02, 0.1),
          "landlords": (0.05, 0.2), "landlord_choice": (25.0, 200.0), "max_ltv": (0.7, 0.95), "max_lti": (3.0, 7.0), "max_payment": (0.3, 0.5),
          "payment_test": (0.0, 0.05), "home_margin": (0.0, 0.04), "savings_gap": (0.0, 0.015), "home_weight": (0.2, 1.0), "patience": (6, 18), "crisis": (0.02, 0.1), "crisis_cost": (0.5, 0.9), "forced_discount": (0.0, 0.4),
          "leave_years": (25.0, 100.0), "save_share": (0.0, 0.2), "save_target": (0.1, 0.4), "first_debt": (0.2, 0.8), "owners": (0.5, 0.8),
          "keep_months": (1.0, 6.0), "first_price": (3.5, 7.0), "bands": (5, 20)}


def region(pool):
    rows = cases(pool, {f"{k}={v}": {k: v} for k, pair in RANGES.items() for v in pair}, range(BASE + 400, BASE + (401 if TRIAL else 404)), 240 if TRIAL else 360)
    return {k: {n: s.get(n) for n in ("worlds", "stable", "errors", "price_to_income", "yearly_swing", "unemployment", "most_unemployment")}
            for k, s in ((k, summary(v)) for k, v in rows.items())}


def long(pool):
    rows = cases(pool, {"base": {}}, range(BASE + 1000, BASE + (1008 if TRIAL else 1100)), 1020)["base"]
    return summary(rows) | {"rows": rows, "worst": sorted((r.get("most_unemployment", 1.0) for r in rows), reverse=True)[:6]}


PARTS = {"accounts": accounts, "homes": homes, "causes": causes, "extreme": extremes, "map": region, "long": long}

if __name__ == "__main__" and "--try" in sys.argv:       # quick look at chosen settings
    warnings.simplefilter("ignore")
    variants = json.loads(sys.argv[2])
    with Pool(4) as pool:
        got = {k: summary(v) for k, v in cases(pool, {str(v): v for v in variants}, range(94000, 94000 + int(sys.argv[3])), int(sys.argv[4])).items()}
    for i, k in enumerate(got):
        print(i, k, got[k]["stable"], "of", got[k]["worlds"], got[k]["errors"])
    for f in max(got.values(), key=len):
        if f not in ("worlds", "stable", "errors"):
            print(f"{f:22}", *["%9.3f ±%6.3f" % (v[f][1], v[f][2] - v[f][1]) if v.get(f) else " " * 17 for v in got.values()])
elif __name__ == "__main__":
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    chosen = [a for a in sys.argv[1:] if a in PARTS] or list(PARTS)
    with Pool(min(4, os.cpu_count() or 1)) as workers:
        for part in chosen:
            result = PARTS[part](workers)
            saved = json.load(open(OUT)) if os.path.exists(OUT) else {}
            saved[part] = json.loads(json.dumps(result))
            json.dump(saved, open(OUT, "w"), indent=1)
            print(part, "done", flush=True)
