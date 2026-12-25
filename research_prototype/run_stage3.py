"""Stage 3 tests. Pass marks are in docs/research/VALIDATION_REPORT.md and were fixed first.

python run_stage3.py [--trial] [part ...]   parts: spending market links switches liquidity extreme map long
Results are merged into results_stage3_repaired.json. --trial uses other seeds and a separate file.
"""

import copy
import json
import os
import sys
import warnings
from multiprocessing import Pool

import numpy as np

from capitalworld_sim.credit import CreditEconomy, CreditParams
from capitalworld_sim.economy import DAYS
from capitalworld_sim.equity import EquityParams, ShareEconomy
from run_stage2 import cycle

TRIAL = "--trial" in sys.argv
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trial_stage3.json" if TRIAL else "results_stage3_repaired.json")
BASE = 92000 if TRIAL else 65000
OPEN, SETTLE = 240, 60               # months before the market opens, and before anything is measured
COST = 0.0025                        # cost of each trade for the test strategies, hypothetical
FAIL = (ArithmeticError, ValueError, OverflowError, np.linalg.LinAlgError)


def world(seed, months, **kw):
    return ShareEconomy(EquityParams(**kw), seed).run(OPEN + SETTLE + months)


def fade(x, lag):
    x = x - x.mean()
    return float((x[lag:] * x[:-lag]).mean() / x.var())


def tail(r):
    s = np.sort(np.abs(r))[::-1]
    k = s.size // 20
    return float(1 / np.log(s[:k] / s[k]).mean())


def interval(values):
    v = np.asarray(values, float)
    v = v[np.isfinite(v)]
    half = 1.96 * v.std(ddof=1) / np.sqrt(v.size)
    return [round(float(v.mean() + s * half), 4) for s in (-1, 0, 1)]


def market_facts(e):
    skip = SETTLE
    g = np.array([d[0] for d in e.daily])[skip * DAYS:]
    r = np.array([d[2] for d in e.daily], float)[skip * DAYS:]
    price = np.array([m[1] for m in e.monthly])[skip:]
    gap = np.array([m[2] for m in e.monthly])[skip:]
    lost = np.array([m[0] == -1 for m in e.monthly])[skip:].cumsum(axis=0)
    col = lambda n: e.series(n)[OPEN + skip:]
    index, value = np.log(col("index")), np.log(col("index_value"))
    same = lost[12:] == lost[:-12]                       # no failure within the year
    own = lambda x: ((x[12:] - x[:-12]) - (x[12:] - x[:-12]).mean(axis=1)[:, None])[same].std()
    move = np.log(col("share_wealth"))
    five = lambda x: x[60:] - x[:-60]
    before = [np.log(price[m - 1, j] / price[m - 13, j]) - np.log(price[m - 1] / price[m - 13]).mean()
              for m, j in zip(*np.where(np.diff(lost, axis=0) > 0)) if m > 13]
    down = g < 0
    return {"daily_swing_pct": 100 * g.std(), "tail": tail(g), "excess_kurtosis": float(((g - g.mean()) ** 4).mean() / g.var() ** 2 - 3),
            "fade_return_1": fade(g, 1), "fade_size_1": fade(abs(g), 1), "fade_size_20": fade(abs(g), 20), "fade_size_100": fade(abs(g), 100),
            "down_day_effect": float(np.corrcoef(g[:-1], abs(g[1:]))[0, 1]),
            "share_swing_pct": 100 * r.std(axis=0).mean(), "share_tail": float(np.mean([tail(r[:, k]) for k in range(0, 100, 5)])),
            "market_part_of_variance": float(g.var() / r.var(axis=0).mean()),
            "within_factor_two": float(((gap > 0.5) & (gap < 2)).mean()), "largest_index_gap": float(np.abs(col("index_mispricing")).max()),
            "price_to_value_swing": float((move[12:] - move[:-12]).std() / (value[12:] - value[:-12]).std()),
            "five_year_link": float(np.corrcoef(five(move), five(value))[0, 1]),
            "company_news_to_noise": float((own(np.log(price / gap)) / own(np.log(gap))) ** 2),
            "before_failure_pct": 100 * float(np.mean(before)) if before else np.nan,
            "return_pct": 1200 * float((index[-1] - index[0]) / (index.size - 1)),
            "worst_year_pct": 100 * float(np.exp((index[12:] - index[:-12]).min()) - 1),
            "crashes_20pct_per_century": crashes(index) * 1200 / index.size,
            "price_earnings": float((col("share_wealth") / col("earnings")).mean()),
            "dealer_capital_least": float(col("dealer_capital").min()), "unfilled": float(col("unfilled").mean()),
            "persistence": float(col("persistence").mean())}


def crashes(index):
    """Separate falls of at least 20% from the last peak, counted once until a new peak."""
    count, fallen, peak = 0, False, index[0]
    for x in index:
        if x >= peak:
            peak, fallen = x, False
        elif x < peak + np.log(0.8) and not fallen:
            count, fallen = count + 1, True
    return count


def strategies(e):
    """What a small outsider would earn a year above the index, after costs, and how often it loses over five years."""
    skip = SETTLE
    price = np.array([m[1] for m in e.monthly])[skip:]
    gap = np.array([m[2] for m in e.monthly])[skip:]
    extra = np.array([m[0] for m in e.monthly], float)[skip:]
    days = np.array([d[2] for d in e.daily], float)[skip * DAYS:].reshape(len(price), DAYS, -1)
    gain = np.exp(days.sum(axis=1))[:-1] * (1 + extra[1:]) - 1
    index = (price[:-1] / price[:-1].sum(axis=1)[:, None] * gain).sum(axis=1)[12:]
    log = np.log(np.maximum(1 + gain, 1e-6))

    def top_fifth(score):
        held, out = np.zeros(gain.shape[1]), []
        for t in range(12, len(gain)):
            new = np.zeros_like(held)
            new[np.argsort(-score(t))[:held.size // 5]] = 5 / held.size
            out.append(new @ gain[t] - COST * np.abs(new - held).sum())
            held = new * (1 + gain[t])
            held /= held.sum()
        return np.array(out)

    made = {"recent winners": top_fifth(lambda t: log[t - 12:t - 1].sum(axis=0)),
            "last month's losers": top_fifth(lambda t: -log[t - 1]),
            "cheapest against value": top_fifth(lambda t: -gap[t]), "equal split": gain[12:].mean(axis=1)}
    result = {}
    for name, r in made.items():
        x = 1200 * (np.log1p(r) - np.log1p(index))
        result[name] = [float(x.mean()), float(np.mean([x[i:i + 60].mean() < 0 for i in range(0, x.size - 59, 60)]))]
    g = np.array([d[0] for d in e.daily])[skip * DAYS:]
    held = np.r_[0, g[:-1] > 0]
    r = np.where(held > 0, g, 0.03 / 252) - COST * np.abs(np.diff(np.r_[0, held]))
    x = 25200 * (np.log1p(r) - np.log1p(g))
    result["daily trend"] = [float(x.mean()), float(np.mean([x[i:i + 1260].mean() < 0 for i in range(0, x.size - 1259, 1260)]))]
    return result


def one_world(job):
    seed, months, kw = job
    try:
        e = world(seed, months, **kw)
        return market_facts(e) | {"profits": strategies(e)}
    except FAIL as error:
        return {"error": repr(error)}


def market(pool):
    w = pool.map(one_world, [(s, 600, {}) for s in range(BASE, BASE + (8 if TRIAL else 40))], chunksize=1)
    ok = [x for x in w if "error" not in x]
    col = lambda k: np.array([x[k] for x in ok])
    names = list(ok[0]["profits"])
    return {"errors": [x["error"] for x in w if "error" in x], "intervals": {k: interval(col(k)) for k in ok[0] if k != "profits"},
            "tail_worlds": float(((col("tail") > 2.5) & (col("tail") < 5) & (col("excess_kurtosis") > 0)).mean()),
            "turbulence_worlds": float(((col("fade_size_1") > col("fade_size_100")) & (col("fade_size_100") > 0)).mean()),
            "unpredictable_worlds": float((abs(col("fade_return_1")) < 0.05).mean()),
            "profits": {n: {"excess_pct_year": interval([x["profits"][n][0] for x in ok]),
                            "five_year_losses": float(np.mean([x["profits"][n][1] for x in ok]))} for n in names}}


def same_side(seed):
    a, b = CreditEconomy(CreditParams(), seed).run(360), ShareEconomy(EquityParams(wealth_link=0.0), seed).run(360)
    return all(np.array_equal(a.series(c), b.series(c), equal_nan=True) for c in a.COLUMNS)


def fall(job):
    """Twin worlds: share prices drop 30% in one of them. Change in goods bought over the next year, in percent."""
    seed, link = job
    base = ShareEconomy(EquityParams(wealth_link=link), seed).run(OPEN + SETTLE)
    other = copy.deepcopy(base)
    other.gap = other.gap + np.log(0.7)
    base.run(12), other.run(12)
    goods = lambda e: e.series("sold")[-12:].sum()
    return 100 * float(np.log(goods(other) / goods(base)))


def links(pool):
    out = {"real side unchanged when off": pool.map(same_side, range(BASE + 100, BASE + 108), chunksize=1)}
    for link in (0.0, 0.032):
        out[f"fall of 30%, link {link}"] = interval(pool.map(fall, [(s, link) for s in range(BASE + 2000, BASE + (2016 if TRIAL else 2160))], chunksize=1))
    for link in (0.0, 0.032, 0.064, 0.128):
        out[f"link {link}"] = many(pool, range(BASE + 180, BASE + 188), 600, wealth_link=link)
    return out


def swings(job):
    """The business-cycle measures of stage 2, with the share market open."""
    seed, link = job
    e = world(seed, 600, wealth_link=link)
    return cycle({c: e.series(c)[OPEN + SETTLE:] for c in CreditEconomy.COLUMNS})


def spending(pool):
    n, out = 8 if TRIAL else 40, {}
    got = pool.map(swings, [(s, link) for link in (0.0, 0.032) for s in range(BASE + 3000, BASE + 3000 + n)], chunksize=1)
    for name, w in (("link off", got[:n]), ("link on", got[n:])):
        out[name] = {k: interval([x[k] for x in w]) for k in ("output_swing_pct", "investment_ratio", "consumption_ratio", "persistence")}
        out[name]["E10a_worlds"] = float(np.mean([x["investment_ratio"] > 1 and x["consumption_ratio"] < 1 for x in w]))
    out["change in consumption ratio"] = interval([b["consumption_ratio"] - a["consumption_ratio"] for a, b in zip(got[:n], got[n:])])
    return out


def steady(job):
    seed, months, kw = job
    try:
        e = world(seed, months, **kw)
    except FAIL as error:
        return {"error": repr(error)}
    c = lambda n: e.series(n)[OPEN:]
    index, output, price = np.log(c("index")), np.log(np.maximum(c("sold"), 1)), c("price")
    usual = np.convolve(output, np.ones(61) / 61, "valid")
    g = np.array([d[0] for d in e.daily])
    return {"unemployment": float(c("unemployment").mean()), "peak": float(c("unemployment").max()),
            "inflation": 1200 * float(np.log(price[-1] / price[0]) / price.size), "spending_swing_pct": 100 * float((output[30:-30] - usual).std()),
            "shop_failures": 12 * float(c("shop_failures").mean()), "return": 1200 * float((index[-1] - index[0]) / index.size),
            "daily_swing": 100 * float(g.std()), "tail": tail(g), "fade_100": fade(abs(g), 100), "largest_gap": float(np.abs(c("index_mispricing")).max()),
            "worst_day_pct": 100 * float(g.min()), "best_day_pct": 100 * float(g.max()), "worst_year_pct": 100 * float(np.exp((index[12:] - index[:-12]).min()) - 1),
            "unfilled": float(c("unfilled").mean()), "unfilled_last_decade": float(c("unfilled")[-120:].mean()),
            "dealer_least": float(c("dealer_capital").min()), "price_earnings": float((c("share_wealth") / c("earnings")).mean())}


def pack(got):
    ok = [x for x in got if "error" not in x]
    good = [x["peak"] <= 0.2 and -2 <= x["inflation"] <= 6 and x["largest_gap"] < np.log(4) for x in ok]
    pick = {"peak": max, "largest_gap": max, "worst_day_pct": min, "best_day_pct": max, "dealer_least": min}
    return {"errors": [x["error"] for x in got if "error" in x], "stable": sum(good) / len(got),
            "real_side_stable": sum(x["peak"] <= 0.2 and -2 <= x["inflation"] <= 6 for x in ok) / len(got)} | {
            k: float(pick.get(k, np.mean)([x[k] for x in ok])) for k in (ok[0] if ok else ())}


def many(pool, seeds, months, **kw):
    return pack(pool.map(steady, [(s, months, kw) for s in seeds], chunksize=1))


def switches(pool):
    options = {"all on": {}, "no switching": dict(switching=False), "no trend followers' pull": dict(trend_pull=0.0),
               "slow news": dict(news_at_once=0.0), "steady dealer": dict(dealer_strain=0.0), "no shock in single shares": dict(own_noise=0.0)}
    return {k: many(pool, range(BASE + 200, BASE + 208), 600, **kw) for k, kw in options.items()}


def sale(seed):
    """Investors sell 2% of every company in one day, with a healthy dealer and with one that lost most of its capital."""
    base, out = world(seed, 0), []
    for weak in (False, True):
        e = copy.deepcopy(base)
        if weak:
            e.books.pay_investors(e.books.cash[1] * 0.95)
        e.capital = e.dealer_capital()
        impact = e.p.price_multiple * 0.02 * np.clip(e.capital, 0.25, 4) ** -e.p.dealer_strain
        calm = copy.deepcopy(e)
        for x, push in ((e, impact), (calm, 0.0)):
            x.gap = x.gap - push
            x.last_move = x.last_move - push
            x.step()
        out += [100 * float(np.log(e.wealth / calm.wealth)), 100 * float(np.std([d[0] for d in calm.daily[-DAYS:]]))]
    return out


def liquidity(pool):
    r = np.array(pool.map(sale, range(BASE + 300, BASE + (308 if TRIAL else 340)), chunksize=1))
    return {"fall_healthy_pct": interval(r[:, 0]), "fall_weak_pct": interval(r[:, 2]), "extra_fall_pct": interval(r[:, 2] - r[:, 0]),
            "extra_daily_swing_pct": interval(r[:, 3] - r[:, 1])}


def extreme(job):
    name, seed = job
    e = world(seed, 0)
    if name == "prices down 90%":
        e.gap = e.gap + np.log(0.1)
    if name == "prices up 10 times":
        e.gap = e.gap + np.log(10)
    if name == "dealer without cash":
        e.books.pay_investors(e.books.cash[1])
    if name == "investors without cash":
        e.books.pay_investors(-e.books.cash[0])
    if name == "policy rate 20%":
        e.policy = 0.2
    if name == "half of deposits gone":
        cut_h, cut_f = e.accounts.households // 2, e.accounts.firms // 2
        e.accounts.post("test shock", -cut_h, -cut_f, issued=-int(cut_h.sum() + cut_f.sum()))
    try:
        e.run(120)
    except FAIL as error:
        return {"error": repr(error)}
    c = lambda n: e.series(n)[-120:]
    return {"finite": bool(np.isfinite([c(n) for n in ("index", "index_value", "index_mispricing", "share_wealth")]).all() and np.isfinite(e.gap).all()),
            "gap_after_10_years": float(np.abs(c("index_mispricing")[-1])), "unemployment_peak": float(c("unemployment").max()),
            "unemployment_last_year": float(c("unemployment")[-12:].mean()), "unfilled": float(c("unfilled").mean()),
            "largest_day_pct": 100 * float(np.abs([d[0] for d in e.daily[-120 * DAYS:]]).max())}


def extremes(pool):
    names = ("prices down 90%", "prices up 10 times", "dealer without cash", "investors without cash", "policy rate 20%", "half of deposits gone")
    got = pool.map(extreme, [(n, s) for n in names for s in range(BASE + 400, BASE + 404)], chunksize=1)
    out = {}
    for i, n in enumerate(names):
        g = got[4 * i:4 * i + 4]
        out[n] = [x["error"] for x in g if "error" in x] or {k: float((max if k == "largest_day_pct" else np.mean)([x[k] for x in g])) for k in g[0]}
    return out


RANGES = {"value_pull": (0.06, 0.24), "trend_pull": (0.75, 2.25), "herding": (1.4, 2.2), "mispricing_pull": (9.0, 36.0), "mood_bias": (-0.65, 0.0),
          "value_noise": (0.38, 1.5), "trend_noise": (1.0, 3.1), "impact": (0.005, 0.015), "own_noise": (0.25, 1.0), "premium": (0.0255, 0.0743),
          "price_multiple": (3.0, 8.0), "dealer_shares": (0.1, 0.4), "dealer_cash": (0.1, 0.4), "dealer_strain": (0.0, 1.0),
          "rate_memory": (12.0, 120.0), "wealth_habit": (0.0, 0.9), "lasting_share": (0.0, 1.0), "wealth_link": (0.0, 0.064)}


def region(pool):
    jobs = [(k, v) for k, pair in RANGES.items() for v in pair]
    got = pool.map(steady, [(s, 480, {k: v}) for k, v in jobs for s in range(BASE + 500, BASE + 504)], chunksize=1)
    return {f"{k}={v}": pack(got[4 * i:4 * i + 4]) for i, (k, v) in enumerate(jobs)}


def long(pool):
    return many(pool, range(BASE + 1000, BASE + (1008 if TRIAL else 1100)), 1140)


PARTS = {"spending": spending, "market": market, "links": links, "switches": switches, "liquidity": liquidity, "extreme": extremes, "map": region, "long": long}

if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    chosen = [a for a in sys.argv[1:] if a in PARTS] or list(PARTS)
    with Pool(min(4, os.cpu_count() or 1)) as workers:
        for part in chosen:
            result = PARTS[part](workers)
            saved = json.load(open(OUT)) if os.path.exists(OUT) else {}
            saved[part] = json.loads(json.dumps(result))
            json.dump(saved, open(OUT, "w"), indent=1)
            print(part, json.dumps(result), flush=True)
