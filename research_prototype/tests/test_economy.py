import numpy as np
import pytest

from capitalworld_sim.economy import GOOD, Accounts, Economy, EconomyParams

SMALL = EconomyParams(households=200, firms=20)


def test_same_seed_gives_same_world():
    a, b = (Economy(SMALL, seed=4).run(24) for _ in range(2))
    assert a.history == b.history
    assert a.history != Economy(SMALL, seed=5).run(24).history


def test_money_is_constant_and_nobody_is_overdrawn():
    e = Economy(SMALL, seed=1)
    before = e.accounts.issued
    e.run(36)                      # each month also runs the exact per-account checks
    assert e.accounts.households.sum() + e.accounts.firms.sum() == before
    assert e.accounts.households.min() >= 0 and e.accounts.firms.min() >= 0


def test_unbalanced_posting_is_refused():
    books = Accounts(np.array([10, 10]), np.array([5]))
    with pytest.raises(ValueError):
        books.post("goods", np.array([-3, 0]), np.array([2]))
    assert books.households.tolist() == [10, 10]


def test_hidden_change_is_caught():
    e = Economy(SMALL, seed=1).run(2)
    e.accounts.households[0] += 1
    with pytest.raises(ArithmeticError):
        e.run(1)


def test_shop_serves_in_order_and_never_oversells():
    e = Economy(EconomyParams(households=3, firms=2, sellers=1), seed=0)
    e.sellers[:] = 0
    e.stock[:] = [5 * GOOD // 2, 0]
    e.demand[:] = 0
    e.sold = e.unmet = 0
    cash = e.accounts.households.copy()
    e._trade_day(np.full(3, GOOD))
    bought = (cash - e.accounts.households) * GOOD / e.price[0]
    assert np.allclose(sorted(bought), [500, 1000, 1000], atol=0.01)
    assert e.stock[0] == 0 and e.sold == 2500 and e.unmet == 500
    assert e.demand[0] == 3 * GOOD          # what was asked for, not what was sold


def test_unemployed_lower_the_wage_they_expect():
    e = Economy(SMALL, seed=2)
    e.employer[0] = -1
    before = e.reserve[0]
    e._pay()
    assert e.reserve[0] == round(before * 0.9)


def test_prices_stay_inside_cost_limits_when_changed():
    e = Economy(SMALL, seed=3)
    e.price[:] = np.round(e.unit_cost() * 1.2)
    e.stock[:] = 0
    before = e.price.copy()
    e._plan_production()
    assert (e.price == before).all()        # already above the upper limit


@pytest.mark.parametrize("bad", [dict(price_rule="x"), dict(sellers=100), dict(stock_low=2.0)])
def test_bad_settings_are_refused(bad):
    with pytest.raises(ValueError):
        EconomyParams(**bad)
