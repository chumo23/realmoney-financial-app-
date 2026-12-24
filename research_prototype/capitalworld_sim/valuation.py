"""PRT-05: discounted cash flow, always reported as a range."""

import numpy as np

MIN_GAP = 0.01


def present_value(cash_flows, required, growth):
    if required - growth < MIN_GAP - 1e-12:
        raise ValueError("required return must exceed growth by at least one percentage point")
    flows = np.asarray(cash_flows, float)
    years = np.arange(1, len(flows) + 1)
    terminal = flows[-1] * (1 + growth) / (required - growth)
    return float((flows / (1 + required) ** years).sum() + terminal / (1 + required) ** len(flows))


def value_range(cash_flows, required_range, growth_range):
    values = [present_value(cash_flows, k, g) for k in required_range for g in growth_range]
    return {"low": min(values), "middle": float(np.median(values)), "high": max(values)}
