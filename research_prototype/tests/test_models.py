import hashlib
import random
from datetime import date
from decimal import Decimal as D

import numpy as np
import pytest
from scipy.stats import norm

from capitalworld_sim import allocation, costs, market, performance, projection, risk, shares, valuation
from capitalworld_sim.ledger import RealEvent, VirtualLedger

# Made-up test values, not estimates of any market.
PARAMS = market.MarketParams(0.0002, 0.03, 0.09, 0.90, 0.01**2, 7.0)


def test_market_constant_variance_case():
    p = market.MarketParams(0.0, 0.0, 0.0, 0.0, 1e-4, 8.0)
    r, h = market.simulate(p, 500, 2000, seed=1)
    assert np.allclose(h, 1e-4)
    assert r.var() == pytest.approx(1e-4, rel=0.02)


@pytest.mark.parametrize("bad", [
    dict(alpha=0.1, gamma=0.1, beta=0.9), dict(nu=3.0), dict(long_run_var=0.0),
    dict(alpha=0.01, gamma=-0.05),
])
def test_market_rejects_bad_parameters(bad):
    base = dict(premium=0, alpha=0.03, gamma=0.09, beta=0.9, long_run_var=1e-4, nu=7)
    with pytest.raises(ValueError):
        market.MarketParams(**{**base, **bad})


def test_market_reproducible():
    def digest(seed):
        return hashlib.sha256(market.simulate(PARAMS, 100, 50, seed)[0].tobytes()).hexdigest()
    assert digest(5) == digest(5) != digest(6)


def test_filter_matches_simulation():
    r, h = market.simulate(PARAMS, 400, 1, seed=2)
    filtered = market.filter_variance(r[:, 0] - PARAMS.premium, 0.03, 0.09, 0.90, 1e-4)
    assert np.allclose(filtered, h[:, 0], rtol=1e-10)


def test_likelihood_matches_direct_formula():
    from scipy.stats import t as student
    r, h = market.simulate(PARAMS, 300, 1, seed=3)
    e = r[:, 0] - PARAMS.premium
    direct = student.logpdf(e, 7, scale=np.sqrt(h[:, 0] * 5 / 7)).sum()
    assert -market._negative_loglik([0.03, 0.09, 0.90, 7.0], e, 1e-4) == pytest.approx(direct)


def test_share_correlation_and_index():
    r, _ = market.simulate(market.MarketParams(0, 0, 0, 0, 1e-4, 8), 200_000, 1, seed=4)
    s = shares.simulate_shares(r[:, 0], [1.2, 0.8], [2e-4, 1e-4], 6, seed=5)
    expected = shares.implied_correlation(1.2, 0.8, 2e-4, 1e-4, 1e-4)
    assert np.corrcoef(s.T)[0, 1] == pytest.approx(expected, abs=0.01)
    calm = shares.implied_correlation(1, 1, 1e-4, 1e-4, 1e-4)
    assert shares.implied_correlation(1, 1, 1e-4, 1e-4, 4e-4) > calm
    shares.check_index_weights([0.5, 0.5], [1.2, 0.8])
    with pytest.raises(ValueError):
        shares.check_index_weights([0.5, 0.5], [1.2, 1.0])


RULES = [
    costs.FeeRule(date(2020, 1, 1), date(2020, 12, 31), D("0.001"), D("8"), D("0.0003"), D("1000"), D("0.0015"), D("1000")),
    costs.FeeRule(date(2021, 1, 1), date(2021, 12, 31), D("0.001"), D("8"), D("0.0003"), D("1000"), D("0.001"), D("1000")),
]


def test_costs():
    old = costs.trading_cost(RULES, date(2020, 12, 31), D("5000.01"))
    new = costs.trading_cost(RULES, date(2021, 1, 1), D("5000.01"))
    assert old["stamp"] == D("9.00") and new["stamp"] == D("6.00")
    assert new["brokerage"] == D("8.00") and new["clearing"] == D("1.50")
    assert new["total"] == D("15.50")
    big = costs.trading_cost(RULES, date(2021, 1, 1), D("10000000"))
    assert big["clearing"] == big["stamp"] == D("1000.00")
    with pytest.raises(LookupError):
        costs.trading_cost(RULES, date(2022, 1, 1), D("100"))
    with pytest.raises(ValueError):
        costs.trading_cost(RULES, date(2021, 1, 1), D("101"), daily_value=D("1000"))


def test_real_spending_does_not_change_score():
    growth = np.array([1.0, 1.02, 0.97, 1.05])
    def score(flows):
        value, before = 1000.0, []
        for g, f in zip(growth, flows):
            value *= g
            before.append(value)
            value += f
        return performance.time_weighted_index(before, flows)
    assert np.allclose(score([0, 0, 0, 0]), score([0, -600, 300, 0]))


def test_drawdown_and_sharpe():
    assert performance.max_drawdown([1, 1.2, 0.9, 1.3]) == pytest.approx(0.25)
    assert performance.sharpe_ratio([0.01, 0.03], [0, 0], 1) == pytest.approx(0.02 / np.sqrt(2e-4))


def test_bootstrap_blocks():
    index = projection.bootstrap_indices(1000, 400, 500, 24, seed=6)
    continued = (index[1:] == (index[:-1] + 1) % 1000).mean()
    assert 1 / (1 - continued) == pytest.approx(24, rel=0.03)
    flat = projection.project_wealth(np.zeros(50), 100, 10, 12, 20, 6, seed=1)
    assert np.allclose(flat, 220)


def test_uncertain_premium_widens_ranges():
    x = np.random.default_rng(3).normal(0.005, 0.045, 360)
    args = (x, 1, 0, 360, 4000, 6, 1)
    def width(w):
        return np.subtract(*np.log(np.percentile(w, [95, 5])))
    known = projection.project_wealth(*args, known_premium=True)
    honest = projection.project_wealth(*args)
    # 30 years ahead from 30 years of history: variance should about double.
    assert width(honest) / width(known) == pytest.approx(np.sqrt(2), rel=0.1)
    assert np.array_equal(honest, projection.project_wealth(*args))
    with pytest.raises(ValueError):
        projection.project_wealth(x[:90], 1, 0, 12, 10, 24, 1)


def test_cvar():
    x = np.random.default_rng(7).normal(size=400_000)
    threshold, average = risk.var_cvar(x, 0.95)
    assert threshold == pytest.approx(norm.ppf(0.95), abs=0.01)
    assert average == pytest.approx(norm.pdf(norm.ppf(0.95)) / 0.05, abs=0.015)
    assert average >= threshold
    with pytest.raises(ValueError):
        risk.var_cvar(x[:1000], 0.95)


def test_shrinkage_and_allocation():
    rng = np.random.default_rng(8)
    truth = np.diag(np.linspace(0.5, 2, 30))
    wins = 0
    for _ in range(20):
        x = rng.multivariate_normal(np.zeros(30), truth, 60)
        shrunk, k = allocation.shrink_covariance(x)
        assert 0 <= k <= 1 and np.linalg.eigvalsh(shrunk).min() > 0
        wins += ((shrunk - truth) ** 2).sum() < ((np.cov(x.T) - truth) ** 2).sum()
    assert wins == 20
    w = allocation.mean_variance(np.diag([1.0, 2.0, 4.0]) * 1e-4, [0.01] * 3, 0.0)
    assert np.allclose(w, np.array([4, 2, 1]) / 7, atol=1e-4)
    w = allocation.mean_variance(np.eye(2) * 1e-4, [0.01, 0.02], 0.018)
    assert np.allclose(w, [0.2, 0.8], atol=1e-4)


def test_valuation():
    assert valuation.present_value([100, 100], 0.10, 0.0) == pytest.approx(1000)
    with pytest.raises(ValueError):
        valuation.present_value([100], 0.05, 0.045)
    r = valuation.value_range([100, 110], [0.09, 0.10], [0.02, 0.03])
    assert r["low"] < r["middle"] < r["high"]


def test_ledger_rules():
    v = VirtualLedger()
    income = RealEvent("a", 1, "income", 100_000)
    assert v.sync(income) and not v.sync(income)
    v.sync(RealEvent("b", 1, "expense", 30_000))
    for kind in ("transfer", "loan_received", "loan_principal", "asset_purchase", "card_payment"):
        v.sync(RealEvent(kind, 1, kind, 999_999))
    assert v.balances["cash"] == 70_000
    v.sync(RealEvent("c", 1, "refund", 10_000, refund_of="b"))
    with pytest.raises(ValueError):
        v.sync(RealEvent("d", 1, "refund", 25_000, refund_of="b"))
    with pytest.raises(ValueError):
        v.sync(RealEvent("b", 2, "expense", 5_000))
    v.sync(RealEvent("b", 2, "expense", 20_000))
    assert v.balances["cash"] == 90_000
    assert not v.sync(RealEvent("e", 1, "expense", 1, settled=False))
    v.sync(RealEvent("a", 2, "deleted"))
    assert v.balances["cash"] == 0 and v.balances["sync_owed"] == -10_000
    assert v.balanced()


def test_shortfall_never_forces_a_sale():
    v = VirtualLedger()
    v.sync(RealEvent("a", 1, "income", 100_000))
    v.buy("t1", "shares", 90_000, 100)
    v.sync(RealEvent("b", 1, "expense", 50_000))
    assert v.balances["shares"] == 90_000 and v.balances["sync_owed"] == -40_100
    with pytest.raises(ValueError):
        v.buy("t2", "shares", 1)
    v.sync(RealEvent("c", 1, "income", 50_000))
    assert v.balances["sync_owed"] == 0 and v.balances["cash"] == 9_900
    assert v.balanced()


def test_ledger_random_events():
    rng = random.Random(9)
    v, latest = VirtualLedger(), {}
    for n in range(20_000):
        action = rng.random()
        try:
            if action < 0.6:
                key = f"e{rng.randrange(4000)}"
                old = latest.get(key)
                event = RealEvent(key, old.version + 1 if old else 1,
                                  rng.choice(["income", "expense", "loan_interest", "transfer", "deleted"]),
                                  rng.randrange(1, 500_000))
                v.sync(event)
                latest[key] = event
            elif action < 0.8:
                v.buy(f"b{n}", "shares", rng.randrange(1, 200_000), rng.randrange(500))
            elif action < 0.9:
                v.sell(f"s{n}", "shares", rng.randrange(1000, 200_000), rng.randrange(500))
            else:
                v.revalue(f"r{n}", "shares", rng.randrange(-20_000, 20_000))
        except ValueError:
            pass
        assert sum(v.balances.values()) == 0 and v.balances["cash"] >= 0
    assert v.balanced()
    sign = {"income": 1, "expense": -1, "loan_interest": -1}
    assert -v.balances["real_world"] == sum(sign.get(e.kind, 0) * e.amount for e in latest.values())
