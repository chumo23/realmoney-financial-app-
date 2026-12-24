"""Stage 1 tests. Pass marks are in docs/research/VALIDATION_REPORT.md and were fixed first.

python run_stage1.py [part ...]   parts: replication supply money rules long extreme map cliff joint
Results are merged into results_stage1.json.
"""

import copy
import json
import os
import sys
import warnings
from multiprocessing import Pool

import numpy as np

from capitalworld_sim.economy import Economy, EconomyParams

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_stage1.json")
WARM = 240


def world(job):
    kw, seed, warm, months, boost = job
    p = EconomyParams(**kw)
    productivity = np.where(np.arange(p.firms) < p.firms // 10, boost, 1.0)
    try:
        e = Economy(p, seed, productivity)
        staff, profit = np.zeros(p.firms), np.zeros(p.firms)
        for m in range(warm + months):
            e.step()
            if m >= warm:
                staff += e.staff()
                profit += e.profit
    except (ArithmeticError, ValueError) as error:
        return {"error": str(error)}
    out = {c: e.series(c)[warm:] for c in e.COLUMNS}
    top = np.arange(p.firms) < p.firms // 10
    out["staff_ratio"] = staff[top].mean() / staff[~top].mean()
    out["profit_ratio"] = profit[top].mean() / profit[~top].mean()
    return out


def twin(job):
    """The same world with and without a shock, sharing every random draw up to it."""
    kind, size, seed, months = job
    base = Economy(seed=seed).run(WARM)
    other = copy.deepcopy(base)
    if kind == "supply":
        other.output = np.round(other.output * size).astype(np.int64)
    else:
        cash = other.accounts.households
        other.add_money(np.round(cash * (size - 1)))
    base.run(months), other.run(months)
    return {c: np.log(other.series(c)[WARM:] / base.series(c)[WARM:]) for c in ("price", "sold")}


def extreme(job):
    name, seed = job
    e = Economy(EconomyParams(sellers=1) if name == "one seller" else EconomyParams(), seed).run(60)
    if name in ("money x10", "money /10"):
        factor = 10 if name.endswith("x10") else 0.1
        e.add_money(np.round(e.accounts.households * (factor - 1)))
    if name == "output halved":
        e.output = e.output // 2
    if name == "90% out of work":
        e.employer[e.rng.random(e.p.households) < 0.9] = -1
    if name == "no stock":
        e.stock[:] = 0
    try:
        e.run(120)
    except ArithmeticError as error:
        return {"error": str(error)}
    values = np.array(e.history)[60:]
    return {"finite": bool(np.isfinite(values).all()), "u": e.series("unemployment")[60:],
            "price": e.series("price")[-1] / e.series("price")[59]}


def many(pool, seeds, months, warm=WARM, boost=1.0, **kw):
    return pool.map(world, [(kw, s, warm, months, boost) for s in seeds], chunksize=1)


def grid(worlds, name):
    return np.array([w[name] for w in worlds if "error" not in w])


def link(x, y):
    return float(np.corrcoef(x, y)[0, 1]) if np.std(x) and np.std(y) else np.nan


def stable(worlds, end=120):
    good = 0
    for w in worlds:
        if "error" not in w:
            drift = abs(np.log(w["price"][-end:].mean() / w["price"][:end].mean()))
            good += bool(w["unemployment"].max() <= 0.2 and drift < np.log(1.25))
    return good / len(worlds)


def interval(values):
    half = 1.96 * values.std(ddof=1) / np.sqrt(values.size)
    return [round(float(100 * (values.mean() + s * half)), 3) for s in (-1, 0, 1)]


def replication(pool):
    w = many(pool, range(1000, 1010), 1200, warm=600)
    u, price, vac = grid(w, "unemployment"), grid(w, "price"), grid(w, "vacancies")
    phillips = [link(a[12:], np.log(b[12:] / b[:-12])) for a, b in zip(u, price)]
    beveridge = [link(a, b) for a, b in zip(u, vac)]
    rigid = grid(many(pool, range(1010, 1014), 1200, warm=0, reservation_cut=0.0), "unemployment")
    money = pool.map(twin, [("money", 1.5, s, 720) for s in range(1020, 1028)], chunksize=1)
    late = {c: np.mean([np.exp(m[c][-120:]).mean() - 1 for m in money]) for c in ("price", "sold")}
    return {"R1_months_inside_0_4.3pct": float((u <= 0.043).mean()), "mean_unemployment": float(u.mean()),
            "highest_unemployment": float(u.max()),
            "R2_months_unmet_below_0.03pct": float((grid(w, "unmet") < 3e-4).mean()),
            "R3_median_share_repricing": float(np.median(grid(w, "repriced"))),
            "R4_median_size_skew": float(np.median(grid(w, "size_skew"))),
            "R5_phillips_negative_worlds": int(np.sum(np.array(phillips) < 0)),
            "R5_beveridge_negative_worlds": int(np.sum(np.array(beveridge) < 0)),
            "R5_mean_links": [float(np.mean(phillips)), float(np.mean(beveridge))],
            "R6_unemployment_without_falling_demands": float(rigid[:, -120:].mean()),
            "R7_money_up_50pct_price_output_change": [float(late["price"]), float(late["sold"])]}


def supply(pool):
    t = pool.map(twin, [("supply", 0.9, s, 36) for s in range(2000, 2040)], chunksize=1)
    return {"E2a_" + c + "_pct_low_mean_high": interval(np.array([x[c][12:36].mean() for x in t])) for c in t[0]}


def money(pool):
    t = pool.map(twin, [("money", 1.05, s, 120) for s in range(2100, 2160)], chunksize=1)
    return {"E2b_output_years_1_4": interval(np.array([x["sold"][:48].mean() for x in t])),
            "E2b_price_years_5_10": interval(np.array([x["price"][48:].mean() for x in t]))}


def rules(pool):
    out, seeds = {}, range(3000, 3010)
    for chance in (0.05, 0.25, 0.5):
        w = many(pool, seeds, 360, price_search=chance)
        price = grid(w, "price")
        band = np.abs(price / np.median(price, axis=1, keepdims=True) - 1) < 0.2
        out[f"E3_search_{chance}"] = {"spread": float(grid(w, "price_spread").mean()), "months_in_band": float(band.mean())}
    for firms in (50, 100, 200):
        w = many(pool, seeds, 360, firms=firms)
        out[f"E4_firms_{firms}"] = {"markup": float(grid(w, "markup").mean()),
                                    "worlds_right_skewed": float((np.median(grid(w, "size_skew"), axis=1) > 0).mean()),
                                    "unemployment": float(grid(w, "unemployment").mean())}
    w = many(pool, seeds, 360, boost=1.1)
    s, q = grid(w, "staff_ratio"), grid(w, "profit_ratio")
    out["E5"] = {"worlds_more_staff_and_profit": float(((s > 1) & (q > 1)).mean()),
                 "mean_staff_ratio": float(s.mean()), "mean_profit_ratio": float(q.mean())}
    off = {"price_search": dict(price_search=0.0), "wages": dict(wage_step=0.0),
           "job_moves": dict(on_job_search=0.0, underpaid_search=0.0)}
    for name, kw in off.items():
        w = many(pool, seeds[:4], 360, **kw)
        out[f"E6_off_{name}"] = {"errors": sum("error" in x for x in w), "spread": float(grid(w, "price_spread").mean()),
                                 "wage_range": float(np.ptp(grid(w, "wage"), axis=1).max()),
                                 "job_moves": float(grid(w, "job_moves").sum()),
                                 "unemployment": float(grid(w, "unemployment").mean())}
    return out


def long(pool):
    w = many(pool, range(4000, 4100), 1200)
    u, price = grid(w, "unemployment"), grid(w, "price")
    return {"E1_accounting_errors": sum("error" in x for x in w), "E13_share_stable": stable(w),
            "unemployment_mean_max": [float(u.mean()), float(u.max())],
            "price_low_high": [float(price.min()), float(price.max())]}


def extremes(pool):
    out = {}
    names = ("money x10", "money /10", "output halved", "90% out of work", "no stock", "one seller")
    got = pool.map(extreme, [(n, s) for n in names for s in range(5000, 5004)], chunksize=1)
    for i, n in enumerate(names):
        g = got[4 * i:4 * i + 4]
        out[n] = [x["error"] for x in g if "error" in x] or {
            "all_finite": all(x["finite"] for x in g),
            "unemployment_peak_and_last_year": [float(max(x["u"].max() for x in g)), float(np.mean([x["u"][-12:].mean() for x in g]))],
            "price_level_after_10_years": float(np.mean([x["price"] for x in g]))}
    return out


RANGES = {
    "price_search": (0.05, 1.0), "shortage_search": (0.05, 1.0), "job_visits": (1, 15), "on_job_search": (0.0, 0.5),
    "reservation_cut": (0.02, 0.3), "spending_power": (0.8, 0.97), "sellers": (3, 15), "wage_patience": (6, 48),
    "wage_step": (0.005, 0.05), "price_step": (0.005, 0.05), "price_chance": (0.25, 1.0), "stock_high": (0.5, 2.0),
    "markup_high": (1.05, 1.4), "buffer": (0.0, 0.5),
}


def region(pool):
    jobs = [(k, v) for k, pair in RANGES.items() for v in pair]
    got = pool.map(world, [({k: v}, s, WARM, 360, 1.0) for k, v in jobs for s in range(6000, 6004)], chunksize=1)
    out = {}
    for i, (k, v) in enumerate(jobs):
        w = got[4 * i:4 * i + 4]
        u = grid(w, "unemployment")
        out[f"{k}={v}"] = {"stable": stable(w), "unemployment": float(u.mean()), "peak": float(u.max()),
                           "markup": float(grid(w, "markup").mean()), "unmet": float(grid(w, "unmet").mean())}
    return out


def cliff(pool):
    """Follow-up to the map: where the wage-patience setting stops being safe."""
    got = pool.map(world, [({"wage_patience": v}, s, WARM, 360, 1.0) for v in (9, 12, 18) for s in range(6100, 6104)], chunksize=1)
    return {f"wage_patience={v}": {"stable": stable(got[4 * i:4 * i + 4]),
                                   "unemployment": float(grid(got[4 * i:4 * i + 4], "unemployment").mean())}
            for i, v in enumerate((9, 12, 18))}


def joint(pool):
    """Follow-up to the map: change every setting at once, inside the single-setting ranges."""
    rng = np.random.default_rng(6200)
    draws = []
    for _ in range(40):
        kw = {k: float(rng.uniform(*pair)) for k, pair in (RANGES | {"wage_patience": (18, 48)}).items()}
        draws.append(kw | {k: round(kw[k]) for k in ("job_visits", "sellers", "wage_patience")})
    got = pool.map(world, [(kw, 6200 + i, WARM, 360, 1.0) for i, kw in enumerate(draws)], chunksize=1)
    failed = [{k: round(v, 3) for k, v in kw.items()} for kw, w in zip(draws, got) if not stable([w])]
    return {"stable": stable(got), "settings": len(draws), "failed": failed}


PARTS = {"replication": replication, "supply": supply, "money": money, "rules": rules, "long": long,
         "extreme": extremes, "map": region, "cliff": cliff, "joint": joint}

if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    chosen = sys.argv[1:] or list(PARTS)
    with Pool(min(4, os.cpu_count() or 1)) as workers:
        for part in chosen:
            result = PARTS[part](workers)
            saved = json.load(open(OUT)) if os.path.exists(OUT) else {}
            saved[part] = json.loads(json.dumps(result))
            json.dump(saved, open(OUT, "w"), indent=1)
            print(part, json.dumps(result, indent=1), flush=True)
