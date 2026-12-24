"""FIN-01: GJR-GARCH(1,1) market index with Student-t shocks.

Variance equation: Glosten, Jagannathan and Runkle (1993), in the common form where
gamma applies after negative shocks. Student-t errors: Bollerslev (1987).
"""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import minimize
from scipy.signal import lfilter
from scipy.special import gammaln


@dataclass(frozen=True)
class MarketParams:
    """Daily values in decimals: a 1% move is 0.01."""

    premium: float
    alpha: float
    gamma: float
    beta: float
    long_run_var: float
    nu: float

    def __post_init__(self):
        if self.alpha < 0 or self.beta < 0 or self.alpha + self.gamma < 0:
            raise ValueError("variance coefficients would allow negative variance")
        if self.persistence >= 1:
            raise ValueError("persistence must be below 1")
        if self.nu <= 4:
            raise ValueError("nu must exceed 4 so that kurtosis exists")
        if self.long_run_var <= 0:
            raise ValueError("long-run variance must be positive")

    @property
    def persistence(self) -> float:
        return self.alpha + self.beta + self.gamma / 2

    @property
    def omega(self) -> float:
        return self.long_run_var * (1 - self.persistence)


def standard_t(rng, nu, size):
    """Student-t draws scaled to variance 1."""
    return rng.standard_t(nu, size) * np.sqrt((nu - 2) / nu)


def simulate(params, days, paths, seed, cash_rate=0.0, start_var=None):
    """Return (returns, variances), each of shape (days, paths)."""
    rng = np.random.default_rng(seed)
    h = np.full(paths, params.long_run_var if start_var is None else start_var)
    returns = np.empty((days, paths))
    variances = np.empty((days, paths))
    redraws = 0
    for t in range(days):
        shock = np.sqrt(h) * standard_t(rng, params.nu, paths)
        impossible = cash_rate + params.premium + shock <= -1
        while impossible.any():
            redraws += int(impossible.sum())
            shock[impossible] = np.sqrt(h[impossible]) * standard_t(
                rng, params.nu, int(impossible.sum())
            )
            impossible = cash_rate + params.premium + shock <= -1
        returns[t] = cash_rate + params.premium + shock
        variances[t] = h
        h = params.omega + (params.alpha + params.gamma * (shock < 0)) * shock**2 + params.beta * h
    if redraws > max(1, days * paths / 1_000_000):
        raise RuntimeError(f"{redraws} returns at or below -100%: parameters are not usable")
    return returns, variances


def filter_variance(shocks, alpha, gamma, beta, long_run_var):
    """Variance path implied by observed shocks, starting at the long-run level."""
    omega = long_run_var * (1 - alpha - beta - gamma / 2)
    drive = omega + (alpha + gamma * (shocks[:-1] < 0)) * shocks[:-1] ** 2
    tail, _ = lfilter([1.0], [1.0, -beta], drive, zi=[beta * long_run_var])
    return np.concatenate([[long_run_var], tail])


def _negative_loglik(theta, shocks, long_run_var):
    alpha, gamma, beta, nu = theta
    if alpha < 0 or beta < 0 or alpha + gamma < 0 or alpha + beta + gamma / 2 >= 0.99999 or nu <= 2.05:
        return 1e10
    h = filter_variance(shocks, alpha, gamma, beta, long_run_var)
    if h.min() <= 0:
        return 1e10
    const = gammaln((nu + 1) / 2) - gammaln(nu / 2) - 0.5 * np.log(np.pi * (nu - 2))
    return -np.sum(
        const - 0.5 * np.log(h) - (nu + 1) / 2 * np.log1p(shocks**2 / (h * (nu - 2)))
    )


def _numerical_hessian(func, x, step):
    n = len(x)
    out = np.empty((n, n))
    for i in range(n):
        for j in range(i, n):
            ei, ej = np.eye(n)[i] * step[i], np.eye(n)[j] * step[j]
            out[i, j] = out[j, i] = (
                func(x + ei + ej) - func(x + ei - ej) - func(x - ei + ej) + func(x - ei - ej)
            ) / (4 * step[i] * step[j])
    return out


def fit(returns, cash_rate=0.0):
    """Maximum likelihood with the long-run variance fixed to the sample variance.

    The standard errors ignore uncertainty in the mean and in the long-run variance.
    """
    excess = np.asarray(returns) - cash_rate
    scale = excess.std()
    shocks = (excess - excess.mean()) / scale

    def objective(theta):
        return _negative_loglik(theta, shocks, 1.0)

    best = None
    for start in ([0.03, 0.05, 0.90, 7.0], [0.08, 0.10, 0.80, 10.0]):
        result = minimize(
            objective, start, method="Nelder-Mead",
            options={"xatol": 1e-5, "fatol": 1e-5, "maxiter": 4000, "maxfev": 4000},
        )
        if best is None or result.fun < best.fun:
            best = result
    hessian = _numerical_hessian(objective, best.x, np.array([1e-3, 1e-3, 1e-3, 5e-2]))
    try:
        variances = np.diag(np.linalg.inv(hessian))
        errors = np.sqrt(np.where(variances > 0, variances, np.nan))
    except np.linalg.LinAlgError:
        errors = np.full(4, np.nan)
    return {
        "names": ["alpha", "gamma", "beta", "nu"],
        "estimate": best.x,
        "stderr": errors,
        "premium": float(excess.mean()),
        "long_run_var": float(scale**2),
        "loglik": float(-best.fun - len(shocks) * np.log(scale)),
        "converged": bool(best.success),
    }
