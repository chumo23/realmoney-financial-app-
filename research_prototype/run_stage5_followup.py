"""Follow long worlds that slumped for 20 more years. Usage: python run_stage5_followup.py SEED [SEED ...]"""
import sys

import numpy as np

from capitalworld_sim.innovation import GrowingEconomy

START, LONG_TEST, MONTHS = 360, 1020, 1620  # measurement starts at 360; the long test covers 1,020 months

for seed in map(int, sys.argv[1:]):
    unemployment = GrowingEconomy(seed=seed).run(MONTHS).series("unemployment")[START:]
    print(
        seed,
        f"peak in test {unemployment[:LONG_TEST].max():.2f}",
        f"peak with 20 more years {unemployment.max():.2f}",
        f"last month {unemployment[-1]:.2f}",
    )
