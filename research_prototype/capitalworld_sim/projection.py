"""PRT-02: long-term ranges from the stationary bootstrap (Politis and Romano, 1994).

Uncertainty about the average return is included, following the argument of
Barberis (2000) and Pastor and Stambaugh (2012). The way it is added is our adaptation.
"""

import numpy as np


def _split(seed):
    source = seed if isinstance(seed, np.random.SeedSequence) else np.random.SeedSequence(seed)
    return source.spawn(2)


def bootstrap_indices(sample_size, periods, paths, mean_block, seed):
    if mean_block < 1:
        raise ValueError("mean block length must be at least 1")
    rng = np.random.default_rng(seed)
    index = np.empty((periods, paths), dtype=np.int64)
    index[0] = rng.integers(sample_size, size=paths)
    for t in range(1, periods):
        restart = rng.random(paths) < 1 / mean_block
        fresh = rng.integers(sample_size, size=paths)
        index[t] = np.where(restart, fresh, (index[t - 1] + 1) % sample_size)
    return index


def premium_uncertainty(real_returns, paths, mean_block, seed):
    """One shift per path for not knowing the true average return.

    Resamples whole histories to see how far their average strays from the observed one.
    The scaling corrects two small-sample effects: circular block resampling understates
    the variance of an average by about 2 * mean_block / n for uncorrelated returns, and
    few independent blocks call for Student-t rather than normal tails.
    """
    x = np.asarray(real_returns)
    n = len(x)
    if n < 4 * mean_block:
        raise ValueError("history must be at least four times the mean block length")
    seeds = _split(seed)
    index = bootstrap_indices(n, n, paths, mean_block, seeds[0])
    shift = x[index].mean(axis=0) - x.mean()
    freedom = n / (2 * mean_block) - 1
    tails = np.sqrt(freedom / np.random.default_rng(seeds[1]).chisquare(freedom, paths))
    return shift * tails / np.sqrt(1 - 2 * mean_block / n)


def project_wealth(real_returns, start, contribution, periods, paths, mean_block, seed,
                   known_premium=False):
    """Final real wealth per path. Wealth cannot fall below zero.

    known_premium=True treats the historical average as certain. It gives ranges that
    are too narrow and exists only for comparison.
    """
    x = np.asarray(real_returns)
    path_seed, shift_seed = _split(seed)
    index = bootstrap_indices(len(x), periods, paths, mean_block, path_seed)
    shift = 0.0 if known_premium else premium_uncertainty(x, paths, mean_block, shift_seed)
    wealth = np.full(paths, float(start))
    for t in range(periods):
        growth = np.maximum(1 + x[index[t]] + shift, 0)
        wealth = np.maximum(wealth * growth + contribution, 0)
    return wealth


def summary(wealth, goal):
    levels = np.percentile(wealth, [5, 25, 50, 75, 95])
    return {"percentiles": levels, "shortfall_chance": float(np.mean(wealth < goal))}
