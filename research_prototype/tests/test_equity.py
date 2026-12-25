import numpy as np
import pytest

from capitalworld_sim.credit import CreditEconomy, CreditParams
from capitalworld_sim.equity import EquityParams, ShareBooks, ShareEconomy


@pytest.fixture(scope="module")
def world():
    return ShareEconomy(EquityParams(open_month=24, wealth_link=0.0), 3).run(72)


def books():
    return ShareBooks(np.array([100, 100]), np.array([80, 50]), 1000, 500)


def test_trade_moves_shares_and_cash_between_the_two_sides():
    b = books()
    done = b.trade(np.array([10, -20]), np.array([5.0, 3.0]))
    b.check()
    assert done.tolist() == [10, -20]
    assert b.cash == [1000 - 50 + 60, 500 + 50 - 60]


def test_nobody_sells_shares_they_do_not_have():
    b = books()
    assert b.trade(np.array([99, -99]), np.array([1.0, 1.0])).tolist() == [20, -50]
    b.check()


@pytest.mark.parametrize("wanted", [[20, 40], [-80, -50]])
def test_nobody_spends_cash_they_do_not_have(wanted):
    b = books()
    b.trade(np.array(wanted), np.array([50.0, 70.0]))
    b.check()


def test_damaged_books_are_reported():
    b = books()
    b.cash[0] += 1
    with pytest.raises(ArithmeticError):
        b.check()


def test_share_market_leaves_the_real_side_unchanged_when_the_link_is_off(world):
    plain = CreditEconomy(CreditParams(), 3).run(72)
    for name in plain.COLUMNS:
        assert np.array_equal(plain.series(name), world.series(name), equal_nan=True)


def test_same_seed_gives_the_same_market(world):
    again = ShareEconomy(world.p, 3).run(72)
    assert np.array_equal(again.series("index"), world.series("index"), equal_nan=True)


def test_price_is_value_times_gap(world):
    assert np.allclose(world.share_price() * world.p.shares, world.value * np.exp(world.gap))


def test_failed_company_shares_become_worthless():
    b = books()
    b.relist(np.array([1]))
    b.check()
    assert b.dealer.tolist() == [20, 0] and b.investor.tolist() == [80, 100]


def test_index_return_matches_wealth_dividends_and_losses(world):
    e = ShareEconomy(world.p, 3).run(72)
    before, wealth = e.index, e.share_price().sum()
    e.step()
    extra, price, _ = e.monthly[-1]
    if not (extra == -1).any():
        assert e.index / before == pytest.approx((1 + e.dividend[:e.shops].sum() / (wealth * e.p.shares)) * e.share_price().sum() / price.sum(), rel=1e-6)


def test_value_falls_with_debt_and_rises_with_profit(world):
    e = ShareEconomy(world.p, 3).run(48)
    base = e.company_value()
    e.leverage[0] = 1.0
    assert e.company_value()[0] < base[0]
    e.leverage = world.leverage.copy()
    base = e.company_value()
    e.weights = np.full(4, 0.2)
    base = e.company_value()
    e.reports[-1][1] += 5 * np.abs(e.reports[-1]).mean()
    assert e.company_value()[1] > base[1]


def test_price_fall_lowers_planned_spending():
    e = ShareEconomy(EquityParams(open_month=24, wealth_link=0.032), 4).run(48)
    e.extra_wealth = 0.0
    usual = e._plan_spending().sum()
    e.extra_wealth = -0.1 * e.wealth
    assert e._plan_spending().sum() < usual


def test_weak_dealer_moves_prices_more():
    a, b = (ShareEconomy(EquityParams(open_month=24), 5).run(30) for _ in range(2))
    a.capital, b.capital, a.unfilled, b.unfilled = 1.0, 0.25, np.zeros(2), np.zeros(2)
    target = a.log_value.copy()
    before = a.gap.copy()
    a._share_day(target), b._share_day(target)
    assert np.abs(b.gap - before).sum() == pytest.approx(2 * np.abs(a.gap - before).sum(), rel=0.3)


def test_only_the_gap_between_price_and_value_adds_spending():
    e = ShareEconomy(EquityParams(open_month=24, value_noise=0.0, trend_noise=0.0, trend_pull=0.0), 6).run(30)
    assert np.allclose(e.gap, 0) and abs(e.extra_wealth) < 1e-3 * e.wealth


def test_a_quarter_with_losses_everywhere_does_not_break_values(world):
    e = ShareEconomy(world.p, 3).run(48)
    usual = e.company_value().sum()
    for month in range(-3, 0):
        e.reports[month] = -np.abs(e.reports[month])
    assert 0 < e.company_value().sum() < 2 * usual
