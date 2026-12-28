"""Final tests of customers' reaction to the price of a shop that the player runs. Marks are in VALIDATION_REPORT.md.

    python run_shop_prices.py [prices] [pairs]
"""
import copy
import json
import os
import sys
import warnings
from multiprocessing import Pool

import numpy as np

import run_stage6 as six

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_shop_prices.json")
CASES = {"automatic": {}, "20% over cost": {"price": 1.2}, "60% over cost": {"price": 1.6}, "three times cost": {"price": 3.0},
         "below cost": {"price": 0.95}, "pays 20% more": {"pay": 1.2}}


@six.guarded
def shop(seed):
    """Ten years of the shop in the middle by value, once with each decision."""
    first, months, out = six.fresh(seed, 0), 120, {}
    middle = first.to_ringgit(first.control_price(six.middle_company(first))[1])
    for name, choice in CASES.items():
        e, play = copy.deepcopy(first), six.owner(**choice)
        six.money(e, "money", 1.2 * middle)
        for m in range(months):
            play(e, m)
            e.run(1)
        out[name] = 100 * (max(np.prod(1 + np.array(e.monthly_score)), 1e-4) ** (12 / months) - 1)
    return out


def prices(pool):
    return pool.map(shop, range(89000, 89040), chunksize=1)


def pairs(pool):
    """The 40 worlds of test Y14, played again. Without a player nothing changed, so those runs are not repeated."""
    return pool.map(six.century, [(s, True) for s in range(88600, 88640)], chunksize=1)


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    with Pool(4) as pool:
        for part in sys.argv[1:] or ("prices", "pairs"):
            got = {"prices": prices, "pairs": pairs}[part](pool)
            done = json.load(open(OUT)) if os.path.exists(OUT) else {}
            json.dump(done | {part: got}, open(OUT, "w"), indent=1, default=float)
            print(part, "done", flush=True)
