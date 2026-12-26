"""Stage 5 tests. Pass marks are in docs/research/VALIDATION_REPORT.md and were fixed first.

python run_stage5.py [--trial] [part ...]   parts: accounts worlds causes spread extreme map long
Results are merged into results_stage5_repaired.json. --trial uses other seeds and a separate file.
"""

import copy
import json
import os
import sys
import warnings
from multiprocessing import Pool

import numpy as np

import run_stage4
from capitalworld_sim.housing import HousingEconomy, HousingParams
from capitalworld_sim.innovation import GrowingEconomy, GrowthParams
from run_stage4 import FAIL, OPEN, SETTLE, interval

TRIAL = "--trial" in sys.argv
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trial_stage5.json" if TRIAL else "results_stage5_repaired.json")
BASE = 98000 if TRIAL else 82000          # 80000 to 81099 were used by the first version
START = OPEN + SETTLE


def crises(failed, gap=12):
    """First months of system-wide crises: banks with a fifth of all bank assets fail within a year.
    The threshold is the closure share in Laeven and Valencia (2020)."""
    year = np.convolve(failed, np.ones(12))[: failed.size]
    starts, last = [], -10 ** 6
    for i in np.flatnonzero(year >= 0.2):
        if i - last > gap:
            starts.append(int(i))
        last = i
    return starts


def facts(e):
    col = lambda c: e.series(c)[START:]
    out, years = run_stage4.facts(e), (len(e.history) - START) / 12
    tech, made, price = col("productivity"), col("output"), col("price")
    pace = lambda x: 100 * float(np.log(x[-24:].mean() / x[:24].mean())) / (years - 2)
    out |= {"growth": pace(tech), "output_growth": pace(made), "real_wage_growth": pace(col("wage") / price),
            "machine_growth": pace(col("machines") * tech), "ideas": float(col("new_ideas").sum()) / years,
            "copies": float(col("copies").sum()) / years, "researchers": float(col("research_staff").mean()),
            "price_to_value_low": float(np.exp(col("index_mispricing").min())), "price_to_value_high": float(np.exp(col("index_mispricing").max())),
            "shop_failures_pct": 12 * float(col("shop_failures").mean()) / e.shops * 100}
    if not e.banks_ready:
        return out | {"years": years}
    failed = col("failed_assets")
    starts, real = crises(failed), np.log(made / tech)
    dips = [100 * float(real[i:i + 24].mean() - real[i - 36:i - 12].mean()) for i in starts if i >= 36 and i + 24 <= real.size]
    return out | {"years": years, "crises": len(starts), "crisis_dip": float(np.mean(dips)) if dips else np.nan, "dips": dips,
                  "banks_failed_yearly": float(col("banks_failed").sum()) / years, "spread_failures_yearly": float((col("banks_failed") - col("banks_failed_first")).sum()) / years,
                  "widest_failure": float(np.convolve(failed, np.ones(12)).max()), "months_with_failures": int((col("banks_failed") > 0).sum()), "alone": int((col("banks_failed") == 1).sum()),
                  "rescue_cost": 100 * float(col("bank_cost").sum()) / years, "banks_not_lending": float(col("banks_not_lending").mean()),
                  "bank_equity_share": float(e.accounts.equity / (e.accounts.outside_assets().sum() + e.claims().sum())),
                  "interbank_share": float(col("interbank_share").mean())}


def one(job):
    seed, months, kw = job
    try:
        return facts(GrowingEconomy(GrowthParams(**kw), seed).run(START + months))
    except FAIL as error:
        return {"error": repr(error), "stable": False}


def cases(pool, variants, seeds, months):
    jobs = [(s, months, kw) for kw in variants.values() for s in seeds]
    rows, n = pool.map(one, jobs, chunksize=1), len(seeds)
    return {name: rows[i * n:(i + 1) * n] for i, name in enumerate(variants)}


def summary(rows):
    ok = [r for r in rows if "error" not in r]
    out = {"worlds": len(rows), "stable": sum(r["stable"] for r in rows), "errors": [r["error"] for r in rows if "error" in r]}
    if ok:
        out |= {k: interval([r[k] for r in ok if k in r]) for k in ok[0] if k not in ("stable", "dips")}
        if "crises" in ok[0]:
            years, count = sum(r["years"] for r in ok), np.array([r["crises"] for r in ok])
            boot = np.random.default_rng(0).choice(count, (4000, count.size)).sum(axis=1) / years * 100
            out["crises_per_100_years"] = [float(np.quantile(boot, 0.025)), 100 * int(count.sum()) / years, float(np.quantile(boot, 0.975))]
            out["all_dips"] = interval([d for r in ok for d in r["dips"]])
    return out


def worlds(pool):
    rows = cases(pool, {"base": {}}, range(BASE, BASE + (8 if TRIAL else 40)), 480)["base"]
    return summary(rows) | {"rows": rows}


CAUSES = {"base": {}, "one bank": dict(several_banks=False), "state covers other banks": dict(guarantee=True), "no state backstop": dict(backstop=1.0), "twice the bank capital": dict(capital_scale=1.2),
          "a quarter less bank capital": dict(capital_scale=0.45), "no research": dict(innovation=False), "twice the research": dict(research=0.08),
          "half the research": dict(research=0.02), "no copying": dict(to_new=1.0, research=0.02)}


def causes(pool):
    got = cases(pool, CAUSES, range(BASE + 100, BASE + (104 if TRIAL else 124)), 360)
    out = {}
    for name, rows in got.items():
        both = [(a, b) for a, b in zip(rows, got["base"]) if "error" not in a and "error" not in b]
        out[name] = summary(rows) | {f"{k}_change": interval([a[k] - b[k] for a, b in both]) for k in
                                     ("growth", "output_growth", "real_wage_growth", "unemployment", "output_swing_pct", "banks_failed_yearly", "crises", "rescue_cost")
                                     if k in both[0][0] and k in both[0][1]}
    return out


def shocked(job):
    """The largest bank loses its capital and a tenth of its assets. The same world without the loss is the comparison."""
    seed, name, kw = job
    try:
        world = GrowingEconomy(GrowthParams(**kw), seed).run(START)
        twin = [world, copy.deepcopy(world)]
        books = twin[0].accounts
        j = int(books.outside_assets().argmax())
        loss = int(max(books.by[j], 0) + 0.1 * books.outside_assets()[j])
        books.due = -loss * (np.arange(books.count) == j)
        books.post("test loss", issued=-loss, equity=-loss)
        a, b = (e.run(60) for e in twin)
        c = lambda e, n: e.series(n)[START:]
        level = lambda n, m: 100 * float(np.log(c(a, n)[:m].mean() / c(b, n)[:m].mean()))
        others = float(c(a, "banks_failed")[0] - c(a, "banks_failed_first")[0])
        return {"spread": others, "wide": float(others >= 2), "output": level("output", 24), "investment": level("investment", 24), "output_5_years": level("output", 60),
                "unemployment": 100 * float((c(a, "unemployment")[:24] - c(b, "unemployment")[:24]).mean()), "cost": 100 * float((c(a, "bank_cost") - c(b, "bank_cost")).sum()),
                "loss_pct_income": 100 * loss / (12 * float(b.year_income.sum()))}
    except FAIL as error:
        return {"error": repr(error)}


SPREAD = {"base": {}, "no state backstop": dict(backstop=1.0), "state covers other banks": dict(guarantee=True), "no loans between banks": dict(interbank=0.0, partners=0.0), "links 1": dict(partners=1.0), "links 2": dict(partners=2.0), "links 5": dict(partners=5.0),
          "links 7": dict(partners=7.0), "twice the bank capital": dict(capital_scale=1.2), "twice the loans between banks": dict(interbank=0.4)}


def spread(pool):
    n = 8 if TRIAL else 40
    got = pool.map(shocked, [(s, name, kw) for name, kw in SPREAD.items() for s in range(BASE + 200, BASE + 200 + n)], chunksize=1)
    out = {}
    for i, name in enumerate(SPREAD):
        g = got[i * n:(i + 1) * n]
        ok = [x for x in g if "error" not in x]
        out[name] = {"worlds": n, "errors": [x["error"] for x in g if "error" in x]} | {k: interval([x[k] for x in ok]) for k in ok[0]}
    return out


def apart(job):
    """With stage 5 switched off, stage 4 is unchanged, and opening the banks and research does not change the past."""
    off, on = (GrowingEconomy(GrowthParams(several_banks=v, innovation=v), job).run(300) for v in (False, True))
    old = HousingEconomy(HousingParams(), job).run(300)
    same = lambda a, b, n: all(np.array_equal(a.series(c)[:n], b.series(c)[:n], equal_nan=True) for c in HousingEconomy.COLUMNS)
    return same(off, old, 300) and same(on, old, OPEN - 1)


def accounts(pool):
    return pool.map(apart, range(BASE + 300, BASE + (304 if TRIAL else 308)), chunksize=1)


def extreme(job):
    name, seed = job
    kw = {"no bank capital target": dict(capital_scale=0.05), "ideas ten times as often": dict(find_chance=1.2)}.get(name, {})
    try:
        e = GrowingEconomy(GrowthParams(**kw), seed).run(OPEN + 60)
        books = e.accounts
        if name == "every bank loses its capital":
            books.due = -np.maximum(books.by, 0) - 1
            books.post("test loss", issued=int(books.due.sum()), equity=int(books.due.sum()))
        if name == "policy rate 20%":
            e.policy = 0.2
        if name == "half of deposits gone":
            h, f = books.households // 2, books.firms // 2
            books.post("test shock", -h, -f, issued=-int(h.sum() + f.sum()))
        if name == "all best machines lost":
            e.saves_use[:] = e.saves_make[:] = 0.7
        e.run(120)
    except FAIL as error:
        return {"error": repr(error)}
    c = lambda n: e.series(n)[-120:]
    return {"finite": bool(np.isfinite([c(n) for n in ("home_price", "output", "price", "productivity", "bank_equity", "index")]).all()),
            "unemployment_peak": float(c("unemployment").max()), "unemployment_last_year": float(c("unemployment")[-12:].mean()),
            "banks_failed": float(c("banks_failed").sum()), "rescue_cost_pct_income": 100 * float(c("bank_cost").sum()), "productivity": float(c("productivity")[-1])}


def extremes(pool):
    names = ("no shock", "every bank loses its capital", "policy rate 20%", "half of deposits gone", "no bank capital target", "ideas ten times as often", "all best machines lost")
    got = pool.map(extreme, [(n, s) for n in names for s in range(BASE + 400, BASE + 404)], chunksize=1)
    return {n: [x["error"] for x in got[4 * i:4 * i + 4] if "error" in x] or {k: float(np.mean([x[k] for x in got[4 * i:4 * i + 4]])) for k in got[4 * i]}
            for i, n in enumerate(names)}


RANGES = {"banks": (5, 10), "size_shape": (1.2, 4.0), "interbank": (0.05, 0.35), "partners": (1.0, 7.0), "closing_cost": (0.0, 0.2), "capital_scale": (0.5, 1.0),
          "capital_spread": (0.0, 0.3), "reopen_with": (0.5, 1.5), "lend_floor": (0.25, 0.75), "move_bank": (0.0, 0.3), "shut_months": (0, 6), "tax_pause": (0.05, 1.0), "backstop": (0.2, 0.6), "research": (0.02, 0.08), "to_new": (0.25, 0.75),
          "find_chance": (0.05, 0.15), "step_range": (0.1, 0.2), "payback": (3.0, 18.0), "wages_follow": (0.5, 1.0), "capital_glide": (12.0, 120.0)}


def region(pool):
    rows = cases(pool, {f"{k}={v}": {k: v} for k, pair in RANGES.items() for v in pair}, range(BASE + 500, BASE + (502 if TRIAL else 504)), 360)
    keep = ("worlds", "stable", "errors", "crises_per_100_years", "growth", "unemployment", "most_unemployment", "inflation")
    return {k: {n: s.get(n) for n in keep} for k, s in ((k, summary(v)) for k, v in rows.items())}


def long(pool):
    rows = cases(pool, {"base": {}}, range(BASE + 1000, BASE + (1008 if TRIAL else 1100)), 1020)["base"]
    return summary(rows) | {"rows": rows, "worst": sorted((r.get("most_unemployment", 1.0) for r in rows), reverse=True)[:6]}


PARTS = {"accounts": accounts, "worlds": worlds, "causes": causes, "spread": spread, "extreme": extremes, "map": region, "long": long}

if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    chosen = [a for a in sys.argv[1:] if a in PARTS] or list(PARTS)
    with Pool(min(4, os.cpu_count() or 1)) as workers:
        for part in chosen:
            result = PARTS[part](workers)
            saved = json.load(open(OUT)) if os.path.exists(OUT) else {}
            saved[part] = json.loads(json.dumps(result))
            json.dump(saved, open(OUT, "w"), indent=1)
            print(part, "done", flush=True)
