"""FIN-02: fictional shares driven by the market and company-specific shocks."""

import numpy as np

from .market import standard_t


def check_index_weights(weights, betas, tolerance=1e-9):
    if abs(np.sum(weights) - 1) > tolerance:
        raise ValueError("index weights must sum to 1")
    if abs(np.dot(weights, betas) - 1) > tolerance:
        raise ValueError("weighted average sensitivity must equal 1")


def simulate_shares(market_returns, betas, specific_vars, nu, seed, cash_rate=0.0):
    """Return shape (days, shares). No share has a hidden excess return."""
    betas, specific_vars = np.asarray(betas), np.asarray(specific_vars)
    rng = np.random.default_rng(seed)
    excess = np.asarray(market_returns)[:, None] - cash_rate
    noise = np.sqrt(specific_vars) * standard_t(rng, nu, (len(excess), len(betas)))
    returns = cash_rate + excess * betas + noise
    if (returns <= -1).any():
        raise RuntimeError("a share lost 100% or more in a day: parameters are not usable")
    return returns


def implied_correlation(beta_i, beta_j, var_i, var_j, market_var):
    total_i = beta_i**2 * market_var + var_i
    total_j = beta_j**2 * market_var + var_j
    return beta_i * beta_j * market_var / np.sqrt(total_i * total_j)
