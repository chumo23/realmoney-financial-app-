"""PRT-01: performance that ignores money added or spent in real life."""

import numpy as np


def time_weighted_index(values_before_flow, flows):
    """Index starting at 1, one entry per valuation.

    values_before_flow[k] is the value just before flows[k] is added.
    The first value must be the opening value, with flows[0] the opening adjustment.
    """
    values = np.asarray(values_before_flow, float)
    after = values + np.asarray(flows, float)
    if (after[:-1] <= 0).any():
        raise ValueError("return is undefined after a zero or negative opening value")
    return np.concatenate([[1.0], np.cumprod(values[1:] / after[:-1])])


def sharpe_ratio(returns, cash_returns, periods_per_year=252):
    """Sharpe (1994): mean over sample deviation of the differential return, annualised."""
    difference = np.asarray(returns) - np.asarray(cash_returns)
    deviation = difference.std(ddof=1)
    if deviation == 0:
        raise ValueError("Sharpe ratio is undefined without variation")
    return difference.mean() / deviation * np.sqrt(periods_per_year)


def max_drawdown(index):
    index = np.asarray(index, float)
    return float(np.max(1 - index / np.maximum.accumulate(index)))
