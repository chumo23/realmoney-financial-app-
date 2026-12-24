"""PRT-03: VaR and CVaR (Rockafellar and Uryasev, 2000) with breach tests."""

import numpy as np
from scipy.special import xlogy
from scipy.stats import chi2

MIN_TAIL_SAMPLES = 100


def var_cvar(losses, level):
    losses = np.sort(np.asarray(losses, float))
    n = len(losses)
    if n * (1 - level) < MIN_TAIL_SAMPLES - 1e-9:
        raise ValueError("too few samples beyond the threshold for a reliable figure")
    threshold = losses[int(np.ceil(n * level - 1e-9)) - 1]
    cvar = threshold + np.maximum(losses - threshold, 0).mean() / (1 - level)
    return float(threshold), float(cvar)


def breach_tests(breaches, expected_rate):
    """P-values: Kupiec coverage and Christoffersen independence and joint tests."""
    b = np.asarray(breaches, bool)
    n, x = len(b), int(b.sum())
    if n < 1000:
        raise ValueError("these tests are too weak below 1,000 observations")

    def loglik(p, hits, misses):
        return xlogy(hits, p) + xlogy(misses, 1 - p)

    coverage = 2 * (loglik(x / n, x, n - x) - loglik(expected_rate, x, n - x))
    before, after = b[:-1], b[1:]
    n01, n00 = int((~before & after).sum()), int((~before & ~after).sum())
    n11, n10 = int((before & after).sum()), int((before & ~after).sum())
    p01 = n01 / max(n00 + n01, 1)
    p11 = n11 / max(n10 + n11, 1)
    pooled = (n01 + n11) / (n - 1)
    independence = 2 * (
        loglik(p01, n01, n00) + loglik(p11, n11, n10) - loglik(pooled, n01 + n11, n00 + n10)
    )
    return {
        "rate": x / n,
        "coverage_p": float(chi2.sf(max(coverage, 0), 1)),
        "independence_p": float(chi2.sf(max(independence, 0), 1)),
        "joint_p": float(chi2.sf(max(coverage + independence, 0), 2)),
    }
