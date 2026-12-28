"""Stage 6 tests. Pass marks are in docs/research/VALIDATION_REPORT.md and were fixed before the final run.

python run_stage6.py [--trial] [part ...]   parts: market passive random bills strategies size scenarios long
Results are merged into results_stage6.json. --trial uses other seeds and a separate file.
"""

import copy
import functools
import json
import os
import sys
import warnings
from multiprocessing import Pool

import numpy as np

import run_stage5
from capitalworld_sim.innovation import GrowingEconomy
from capitalworld_sim.ledger import RealEvent
from capitalworld_sim.player import PLAYER, PlayerEconomy, PlayerParams
from run_stage3 import market_facts
from run_stage4 import FAIL, OPEN, SETTLE, interval

TRIAL = "--trial" in sys.argv
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trial_stage6.json" if TRIAL else "results_stage6.json")
BASE = int(os.environ.get("BASE", 95100)) if TRIAL else 88000
FIRST = BASE if TRIAL else 87000      # first final run; kept for the parts that the second version cannot change
START = OPEN + SETTLE
RM = 100


def worlds(n):
    return int(os.environ.get("WORLDS", 4)) if TRIAL else n


def money(e, name, ringgit, kind="income"):
    e.sync(RealEvent(name, 1, kind, int(ringgit * RM)))


def fresh(seed, ringgit):
    e = PlayerEconomy(seed=seed).run(START)
    e.join()
    money(e, "start", ringgit)
    return e


def guarded(f):
    @functools.wraps(f)
    def run(job):
        try:
            return f(job)
        except FAIL as error:
            return {"error": repr(error)}
    return run


# --- the share market with investors who learn from company records -------------------
@guarded
def compare(job):
    seed, learn = job
    e = PlayerEconomy(PlayerParams(learn_companies=learn), seed).run(START + 480)
    own = market_facts(e)
    return own | {("homes_" if k in own else "") + k: v for k, v in run_stage5.facts(e).items() if k != "dips"}


def market(pool):
    n = worlds(40)
    got, out = pool.map(compare, [(s, v) for s in range(FIRST + 500, FIRST + 500 + n) for v in (True, False)], chunksize=1), {}
    for name, rows in (("learning", got[::2]), ("before", got[1::2])):
        ok = [r for r in rows if "error" not in r]
        out[name] = {"errors": [r["error"] for r in rows if "error" in r], "stable": sum(r["stable"] for r in ok)} | {
            k: interval([r[k] for r in ok]) for k in ok[0] if k != "stable"}
        out[name]["tail_worlds"] = float(np.mean([2.5 < r["tail"] < 5 and r["excess_kurtosis"] > 0 for r in ok]))
        out[name]["turbulence_worlds"] = float(np.mean([r["fade_size_1"] > r["fade_size_100"] > 0 for r in ok]))
        out[name]["unpredictable_worlds"] = float(np.mean([abs(r["fade_return_1"]) < 0.05 for r in ok]))
    return out


# --- players ------------------------------------------------------------------------
def buy(e, f, n):
    """Buy up to n shares, fewer if the price would run away or the cash is short."""
    while n > 0:
        n, value, cost, move = e.quote(int(f), n)
        if value + cost <= e.ledger.balances["cash"] and move < 0.05:
            return e.trade_shares(int(f), n)
        n = n * 9 // 10


def spend(e, want, part=0.98):
    """Buy shares for a target split of the cash at hand."""
    cash, price = e.ledger.balances["cash"] * part, e.share_price()
    for f in np.flatnonzero(want > 0):
        n = int(cash * want[f] / price[f] / 1.1)
        buy(e, f, n)


def rebalance(e, want):
    """Sell what is above the target split and buy what is below it."""
    price = e.share_price()
    have = e.books.player * price
    goal = want * (have.sum() + e.ledger.balances["cash"]) * 0.97
    for f in np.flatnonzero(have > goal * 1.02):
        e.trade_shares(int(f), -int((have[f] - goal[f]) / price[f]))
    for f in np.flatnonzero(have < goal * 0.98):
        n = int(min(goal[f] - have[f], e.ledger.balances["cash"] * 0.9) / price[f])
        buy(e, f, n)


def top(e, score, count=20):
    want, score = np.zeros(score.size), np.where(e.listed_companies(), score, -np.inf)
    want[np.argsort(-score, kind="stable")[:count]] = 1 / count
    return want


def earnings(e):
    return sum(e.reports[-12:]) / (e.share_price() * e.p.shares)


def recent(e):
    return np.log(e.monthly[-1][1] / e.monthly[-7][1])


def whole(e):
    size = e.share_price() * e.listed_companies()
    return size / size.sum()


def shares_once(pick):
    def play(e, m):
        if m == 0:
            spend(e, pick(e))
        elif m % 12 == 0:
            rebalance(e, whole(e) if pick is whole else np.where(e.books.player > 0, 1, 0) / max((e.books.player > 0).sum(), 1))
    return play


def even(e):
    on = e.listed_companies()
    return on / on.sum()


def middle_company(e):
    """The listed company in the middle by value."""
    on = np.flatnonzero(e.listed_companies())
    return int(on[np.argsort(e.share_price()[on])[on.size // 2]])


def every(months, pick):
    def play(e, m):
        if m % months == 0:
            rebalance(e, pick(e))
    return play


def landlord(borrow):
    def play(e, m):
        for k in np.flatnonzero((e.ask > 0) & (e.owner != PLAYER)):
            if e.ledger.owed or e.homes_held().size >= e.p.most_homes * e.owner.size:
                return
            loan = int(e.largest_home_loan(k) * 0.9) if borrow else 0
            if loan == 0 and borrow:
                continue
            if e.home_offer(k) - loan < 0.95 * e.ledger.balances["cash"]:
                e.buy_home(int(k), loan)
    return play


def owner(**choices):
    def play(e, m):
        if m == 0:                                    # the shop nearest the middle in value
            f = middle_company(e)
            e.buy_business(f)
            for k, v in choices.items():
                setattr(e.businesses[f], k, v)
    return play


STRATEGIES = {
    "whole market": shares_once(whole),
    "equal split, monthly": every(1, even),
    "equal split, yearly": every(12, even),
    "one middle company": shares_once(lambda e: (np.arange(e.shops) == middle_company(e)).astype(float)),
    "cheapest on earnings": every(6, lambda e: top(e, earnings(e))),
    "recent winners": every(1, lambda e: top(e, recent(e))),
    "recent losers": every(1, lambda e: top(e, -recent(e))),
    "homes to let": landlord(False),
    "homes to let, with loans": landlord(True),
    "business, automatic": owner(),
    "business, price 10% over cost": owner(price=1.1),
    "business, price 60% over cost": owner(price=1.6),
    "business, below cost": owner(price=0.95),
    "business, pays 20% more": owner(pay=1.2),
    "business, keeps its profit": owner(keep_profit=1.0),
}


@guarded
def compete(seed):
    first, months, out = fresh(seed, 0), 120, {}
    middle = first.to_ringgit(first.control_price(middle_company(first))[1])
    for name, play in STRATEGIES.items():
        e = copy.deepcopy(first)
        money(e, "money", 1.2 * middle if "business" in name else 1_000_000 if "homes" in name else 200_000)
        for m in range(months):
            play(e, m)
            e.run(1)
        b = e.ledger.balances
        score, market = np.prod(1 + np.array(e.monthly_score)), np.prod(1 + np.array(e.monthly_market))
        yearly = lambda x: 100 * (max(x, 1e-4) ** (12 / months) - 1)
        out[name] = {"score": yearly(score), "market": yearly(market), "ahead": yearly(score) - yearly(market),
                     "worth": yearly(max(e.player_worth(), 1) / -b["real_world"]), "costs": e.to_ringgit(b["costs"]),
                     "lost_control": float(name.startswith("business") and not e.businesses), "taken": sum(" taken" in r for r, _ in e.ledger.entries),
                     "inflation": yearly(e.series("price")[-1] / e.series("price")[-months - 1]), "homes": len(e.homes_held())}
    return out


def strategies(pool):
    got = pool.map(compete, range(BASE + 100, BASE + 100 + worlds(48)), chunksize=1)
    ok = [g for g in got if "error" not in g]
    out = {"errors": [g["error"] for g in got if "error" in g]}
    for name in STRATEGIES:
        x = {k: np.array([g[name][k] for g in ok]) for k in ok[0][name]}
        out[name] = {k: interval(v) for k, v in x.items()} | {
            "beats_market_pct": 100 * float((x["ahead"] > 0).mean()), "worst": float(x["score"].min()), "best": float(x["score"].max()),
            "worth_sd": float(x["worth"].std(ddof=1)), "loses_money_pct": 100 * float((x["worth"] < 0).mean()),
            "against_even": interval([g[name]["score"] - g["equal split, yearly"]["score"] for g in ok]),
            "beats_even_pct": 100 * float(np.mean([g[name]["score"] > g["equal split, yearly"]["score"] for g in ok])),
            "against_automatic": interval([g[name]["worth"] - g["business, automatic"]["worth"] for g in ok])}
    return out


# --- accounts and the one-way link --------------------------------------------------
@guarded
def same(seed):
    old, e = GrowingEconomy(PlayerParams(), seed).run(START + 60), PlayerEconomy(seed=seed).run(START)
    e.join()
    money(e, "pay", 10 ** 7)
    money(e, "bill", 12345, "expense")
    e.run(60)
    return {"same": all(np.array_equal(old.series(c), e.series(c), equal_nan=True) for c in old.COLUMNS)}


def passive(pool):
    return pool.map(same, range(BASE, BASE + worlds(8)), chunksize=1)


@guarded
def wild(seed):
    """Random actions, bills, corrections and scenarios. The engine raises an error if any account is off by one unit."""
    rng, e, months = np.random.default_rng(seed), fresh(seed, 5_000_000), 240
    done = dict.fromkeys(("shares", "homes", "sold_homes", "business", "refused", "scenarios"), 0)
    for m in range(months):
        money(e, f"pay {m}", 3000)
        if rng.random() < 0.8:
            money(e, f"bill {m}", rng.integers(1000, 10 ** 6) if rng.random() < 0.05 else 2000, "expense")
        if m and rng.random() < 0.05:
            e.sync(RealEvent(f"pay {m - 1}", 2, "income", int(rng.integers(0, 600000))))
        if rng.random() < 0.02:
            e.scenario(e.SCENARIOS[rng.integers(6)])
            done["scenarios"] += 1
        for a in rng.integers(4, size=3):
            try:
                if a == 0:
                    e.trade_shares(int(rng.integers(e.shops)), int(rng.integers(-20000, 20000)))
                    done["shares"] += 1
                elif a == 1:
                    k = int(rng.choice(np.flatnonzero((e.ask > 0) & (e.owner != PLAYER))))
                    e.buy_home(k, int(e.largest_home_loan(k) * rng.random()))
                    done["homes"] += 1
                elif a == 2 and e.homes_held().size and rng.random() < 0.5:
                    e.sell_home(int(rng.choice(e.homes_held())))
                    done["sold_homes"] += 1
                elif a == 3 and rng.random() < 0.1:
                    f = int(rng.integers(e.shops))
                    e.buy_business(f)
                    b = e.businesses[f]
                    b.price, b.pay = rng.choice([None, 0.9, 1.2, 1.6]), rng.choice([None, 0.8, 1.2])
                    b.staff, b.work_places, b.keep_profit = rng.choice([None, 3, 12]), rng.choice([None, 3, 12]), rng.random()
                    done["business"] += 1
            except ValueError:
                done["refused"] += 1
        e.run(1)
    return done | {"taken": sum(" taken" in r for r, _ in e.ledger.entries), "entries": len(e.ledger.entries), "balanced": e.ledger.balanced()}


def random(pool):
    return pool.map(wild, range(BASE + 20, BASE + 20 + worlds(40)), chunksize=1)


@guarded
def bill(seed):
    """The same choices with and without one very large real bill, first without loans and then with them."""
    first, out = fresh(seed, 1_500_000), {}
    for name, play in (("shares", STRATEGIES["whole market"]), ("homes", landlord(False)), ("business", owner(price=1.2)), ("loans", landlord(True))):
        pair = []
        for amount in (0, 5_000_000):
            e = copy.deepcopy(first)
            for m in range(60):
                if m == 0:
                    play(e, m)
                if m == 6 and amount:
                    money(e, "hospital", amount, "expense")
                e.run(1)
            pair.append(e)
        a, b = pair
        out[name] = {"same_score": a.monthly_score == b.monthly_score, "score_gap": 100 * float(np.prod(1 + np.array(b.monthly_score)) - np.prod(1 + np.array(a.monthly_score))),
                     "same_assets": np.array_equal(a.books.player, b.books.player) and np.array_equal(a.homes_held(), b.homes_held()),
                     "taken": sum(" taken" in r for r, _ in b.ledger.entries), "owed": b.to_ringgit(b.ledger.owed), "homes": len(b.homes_held())}
    return out


def bills(pool):
    return pool.map(bill, range(BASE + 60, BASE + 60 + worlds(20)), chunksize=1)


# --- the player's size, scenarios and long worlds -----------------------------------
SIZES = (100_000, 500_000, 1_000_000, 10_000_000)


@guarded
def weigh(seed):
    """Put a sum into shares or homes over a month and compare with the same world without the player."""
    first, out = fresh(seed, 0), {}
    base = copy.deepcopy(first).run(60)
    for size in SIZES:
        for name, play in (("shares", STRATEGIES["whole market"]), ("homes", landlord(False))):
            e = copy.deepcopy(first)
            money(e, "size", size)
            before = e.share_price()
            play(e, 0)
            moved = 100 * float(np.log(e.share_price() / before).mean())
            put = e.ledger.balances["shares"] + e.ledger.balances["homes"]
            e.run(60)
            col = lambda x, c: x.series(c)[START:]
            level = lambda c, n: 100 * float(np.log(col(e, c)[:n].mean() / col(base, c)[:n].mean()))
            out[f"{name} {size}"] = {"invested": e.to_ringgit(put), "shares_at_once": moved,
                                     "homes_12": 100 * float(np.log(np.mean(e.levels[-60:-48]) / np.mean(base.levels[-60:-48]))),
                                     "output_60": level("output", 60), "price_60": level("price", 60),
                                     "unemployment_60": 100 * float((col(e, "unemployment") - col(base, "unemployment")).mean())}
    return out


def gather(got):
    ok = [g for g in got if "error" not in g]
    return {"worlds": len(got), "errors": [g["error"] for g in got if "error" in g]} | {
        name: {k: interval([g[name][k] for g in ok]) for k in ok[0][name]} for name in ok[0]}


def size(pool):
    return gather(pool.map(weigh, range(BASE + 200, BASE + 200 + worlds(32)), chunksize=1))


@guarded
def scene(seed):
    first, out = fresh(seed, 0), {}
    base = copy.deepcopy(first).run(60)
    for name in PlayerEconomy.SCENARIOS:
        e = copy.deepcopy(first)
        e.scenario(name)
        e.run(60)
        level = lambda c, a, b: 100 * float(np.log(np.maximum(e.series(c)[START + a:START + b].mean(), 1e-9) / max(base.series(c)[START + a:START + b].mean(), 1e-9)))
        out[name] = {"output_24": level("output", 0, 24), "price_24": level("price", 0, 24), "investment_24": level("investment", 0, 24),
                     "productivity_60": level("productivity", 48, 60),
                     "shares_12": 100 * float(np.mean([np.log(e.monthly[START - OPEN + m][1] / base.monthly[START - OPEN + m][1]).mean() for m in range(12)])),
                     "homes_24": 100 * float(np.log(np.mean(e.levels[-60:-36]) / np.mean(base.levels[-60:-36]))),
                     "unemployment_24": 100 * float((e.series("unemployment")[START:START + 24] - base.series("unemployment")[START:START + 24]).mean())}
    return out


def scenarios(pool):
    return gather(pool.map(scene, range(FIRST + 300, FIRST + 300 + worlds(40)), chunksize=1))


@guarded
def century(job):
    """A player who saves RM1,000 a month and owns shares, homes and a business, for 85 years, against the same world alone."""
    seed, plays = job
    e, n = fresh(seed, 1_000_000), 1020
    for m in range(n):
        if plays:
            money(e, f"pay {m}", 3000)
            money(e, f"bill {m}", 2000, "expense")
            if m == 0:
                owner(price=1.2)(e, m)
            elif m % 24 == 12:
                STRATEGIES["whole market"](e, 12)
            elif m % 24 == 0:
                landlord(True)(e, m)
        e.run(1)
    x = run_stage5.facts(e)
    return {k: x[k] for k in ("stable", "most_unemployment", "unemployment_end", "longest_slump", "growth", "real_wage_growth", "richest_share")} | {
        "homes": len(e.homes_held()), "worth": e.to_ringgit(e.player_worth())}


def long(pool):
    """Worlds without an active player."""
    return pool.map(century, [(s, False) for s in range(FIRST + 600, FIRST + 600 + worlds(100))], chunksize=1)


def pairs(pool):
    """The same worlds with and without an active player."""
    seeds = range(BASE + 600, BASE + 600 + worlds(40))
    got = pool.map(century, [(s, v) for v in (True, False) for s in seeds], chunksize=1)
    return {"player": got[:len(seeds)], "alone": got[len(seeds):]}


PARTS = {f.__name__: f for f in (market, passive, random, bills, strategies, size, scenarios, long, pairs)}

if __name__ == "__main__":
    warnings.simplefilter("ignore")
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
    chosen = [a for a in sys.argv[1:] if not a.startswith("--")] or list(PARTS)
    with Pool(4) as pool:
        for part in chosen:
            done = json.load(open(OUT)) if os.path.exists(OUT) else {}
            done[part] = PARTS[part](pool)
            json.dump(done, open(OUT, "w"), indent=1, default=float)
            print(part, "done", flush=True)
