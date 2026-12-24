"""PRT-04: equal weight as the standard, shrunk mean-variance as the comparison."""

import numpy as np
from scipy.optimize import minimize


def shrink_covariance(returns):
    """Ledoit and Wolf (2004) shrinkage toward a scaled identity. Returns (matrix, intensity)."""
    x = np.asarray(returns, float)
    x = x - x.mean(axis=0)
    n, p = x.shape
    sample = x.T @ x / n
    average = np.trace(sample) / p
    target = average * np.eye(p)
    d2 = ((sample - target) ** 2).sum() / p
    fourth = ((x**2).sum(axis=1) ** 2).sum()
    b2 = min((fourth / n - (sample**2).sum()) / (n * p), d2)
    intensity = b2 / d2 if d2 > 0 else 1.0
    return intensity * target + (1 - intensity) * sample, float(intensity)


def mean_variance(covariance, expected, target):
    """Lowest variance, no short selling, expected return at least the target."""
    expected = np.asarray(expected, float)
    n = len(expected)
    if target > expected.max() + 1e-12:
        raise ValueError("target return cannot be reached")
    scale = np.trace(covariance) / n
    constraints = [
        {"type": "eq", "fun": lambda w: w.sum() - 1, "jac": lambda w: np.ones(n)},
        {"type": "ineq", "fun": lambda w: (w @ expected - target) / np.sqrt(scale),
         "jac": lambda w: expected / np.sqrt(scale)},
    ]
    result = minimize(
        lambda w: w @ covariance @ w / scale, np.full(n, 1 / n),
        jac=lambda w: 2 * covariance @ w / scale, method="SLSQP",
        bounds=[(0, 1)] * n, constraints=constraints, options={"ftol": 1e-12, "maxiter": 500},
    )
    if not result.success:
        raise RuntimeError(f"allocation did not converge: {result.message}")
    weights = np.clip(result.x, 0, None)
    return weights / weights.sum()
