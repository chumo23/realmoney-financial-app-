"""Tests on copies of the player's world. The game itself never changes.

Each copy gets its own luck. A copy with the game's own luck would show the player their future.
"""
import multiprocessing
import os
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

COPIES, AHEAD = 20, 24
PRICES = {"auto": None, "1.05": 1.05, "1.2": 1.2, "1.4": 1.4, "1.6": 1.6}
SHOWS = ("shares", "worth", "unemployment", "output", "homes", "prices")
_economy = None


def _ready(data):
    global _economy
    warnings.simplefilter("ignore")
    _economy = data


def run_copy(data, kind, name, business, luck):
    """Two years of one copy. `kind` is "cause" or "price"; `name` is what changes, or "" for nothing."""
    from game.save import unpack
    e = unpack(data)
    for i, x in enumerate(("rng", "chance", "luck", "fate", "ideas")):
        setattr(e, x, np.random.default_rng([*luck, i]))
    R, start = e.to_ringgit, len(e.history)
    market, worths, markets, profit = e.market, [R(e.player_worth())], [1.0], 0.0
    if kind == "cause" and name:
        e.scenario(name)
    if kind == "price":
        e.businesses[business].price = PRICES[name]
    for _ in range(AHEAD):
        e.run(1)
        worths.append(R(e.player_worth()))
        markets.append(e.market / market)
        profit += R(int(e.profit[business])) if business in e.businesses else 0.0
    line = lambda c: e.series(c)[start - 1:]
    usual = e.series("output")[start - 12:start].mean()
    return {"shares": [100 * (x - 1) for x in markets], "worth": worths, "unemployment": (100 * line("unemployment")).tolist(),
            "output": (100 * (line("output") / usual - 1)).tolist(), "homes": (100 * (line("home_price") / line("home_price")[0] - 1)).tolist(),
            "prices": (100 * (line("price") / line("price")[0] - 1)).tolist(), "profit": profit, "kept": business in e.businesses}


def _job(job):
    return job[1], run_copy(_economy, *job)


def summary(runs):
    """The middle copy and the range that holds 8 in 10 copies, month by month."""
    middle = lambda k: np.round(np.percentile([x[k] for x in runs], [10, 50, 90], axis=0), 2).tolist()
    return {k: middle(k) for k in (*SHOWS, "profit")} | {"kept": sum(x["kept"] for x in runs), "copies": len(runs)}


def run(data, kind, names, business, luck, progress, stop, copies=COPIES, workers=None):
    """Runs every named case on the same kinds of luck. Returns None when stopped."""
    workers = workers or max(1, min(8, (os.cpu_count() or 2) - 2))
    jobs = [(kind, name, business, (*luck, i)) for i in range(copies) for name in names]
    found = {name: [] for name in names}
    pool = ProcessPoolExecutor(workers, multiprocessing.get_context("spawn"), initializer=_ready, initargs=(data,))
    try:
        waiting = [pool.submit(_job, job) for job in jobs]
        for n, done in enumerate(as_completed(waiting), 1):
            name, result = done.result()
            found[name].append(result)
            progress(n / len(jobs))
            if stop():
                return None
    finally:
        pool.shutdown(wait=True, cancel_futures=True)
    return {name: summary(runs) for name, runs in found.items()}
