import copy
import inspect

import numpy as np
import pytest

from capitalworld_sim import ledger, player
from capitalworld_sim.innovation import GrowingEconomy
from capitalworld_sim.ledger import RealEvent
from capitalworld_sim.player import NOBODY, PLAYER, PlayerEconomy, PlayerParams

RM = 100


@pytest.fixture(scope="module")
def start():
    e = PlayerEconomy(seed=11).run(300)
    e.join()
    e.sync(RealEvent("start", 1, "income", 2_000_000 * RM))
    return e


@pytest.fixture
def e(start):
    return copy.deepcopy(start)


def first_shop(e):
    return int(np.flatnonzero(e.listed_companies())[0])


def for_sale(e):
    return int(np.flatnonzero((e.ask > 0) & (e.owner != PLAYER))[0])


def test_joining_needs_an_open_economy():
    with pytest.raises(ValueError):
        PlayerEconomy(seed=1).run(2).join()


def test_a_player_who_buys_nothing_changes_nothing(e):
    alone = GrowingEconomy(PlayerParams(), 11).run(306)
    e.sync(RealEvent("bill", 1, "expense", 500 * RM))
    e.run(6)
    assert all(np.array_equal(alone.series(c), e.series(c), equal_nan=True) for c in alone.COLUMNS)
    assert e.monthly_score == [0.0] * 6


# --- the one-way link ---------------------------------------------------------------
def test_events_count_once_and_corrections_replace(e):
    cash = lambda: e.ledger.balances["cash"] // e.unit
    before = cash()
    pay = RealEvent("pay", 1, "income", 3000 * RM)
    assert e.sync(pay) and not e.sync(pay)
    assert cash() == before + 3000 * RM
    e.sync(RealEvent("pay", 2, "income", 2500 * RM))
    assert cash() == before + 2500 * RM
    assert not e.sync(pay)                                  # an old version arriving late
    e.sync(RealEvent("pay", 3, "deleted"))
    assert cash() == before


def test_refunds_transfers_and_pending_events(e):
    before = e.ledger.balances["cash"]
    e.sync(RealEvent("shoes", 1, "expense", 200 * RM))
    e.sync(RealEvent("back", 1, "refund", 200 * RM, refund_of="shoes"))
    assert not e.sync(RealEvent("later", 1, "expense", 999 * RM, settled=False))
    for kind in ("transfer", "asset_purchase", "asset_sale", "loan_received", "loan_principal", "card_payment"):
        e.sync(RealEvent(kind, 1, kind, 777 * RM))
    assert e.ledger.balances["cash"] == before
    with pytest.raises(ValueError):
        e.sync(RealEvent("again", 1, "refund", 1 * RM, refund_of="shoes"))


def test_nothing_is_written_back():
    with pytest.raises(AttributeError):
        RealEvent("x", 1, "income", 1).amount = 2
    for module in (player, ledger):
        text = inspect.getsource(module)
        assert "import finance" not in text and "from finance" not in text and "open(" not in text


def test_a_bill_changes_no_score_and_sells_nothing(e):
    f, k = first_shop(e), for_sale(e)
    e.trade_shares(f, 5000)
    e.buy_home(k, e.largest_home_loan(k))
    other = copy.deepcopy(e)
    other.sync(RealEvent("hospital", 1, "expense", 9_000_000 * RM))
    assert other.ledger.owed > 0
    with pytest.raises(ValueError):
        other.trade_shares(f, 10)                           # new purchases wait
    e.run(18), other.run(18)
    assert e.monthly_score == other.monthly_score
    assert np.array_equal(e.owner, other.owner) and np.array_equal(e.books.player, other.books.player)
    assert e.player_worth() - other.player_worth() == 9_000_000 * RM * e.unit
    owed = other.ledger.owed
    other.sync(RealEvent("pay", 1, "income", 100 * RM))
    assert other.ledger.owed == owed - 100 * RM * e.unit


# --- shares -------------------------------------------------------------------------
def test_buying_and_selling_costs_money_and_moves_the_price(e):
    f = first_shop(e)
    cash, price = e.ledger.balances["cash"], e.share_price()[f]
    assert e.trade_shares(f, 10_000) == 10_000
    assert e.share_price()[f] > price
    assert e.trade_shares(f, -10_000) == -10_000
    assert e.share_price()[f] == pytest.approx(price, rel=1e-3)
    lost = cash - e.ledger.balances["cash"]
    assert lost == pytest.approx(e.ledger.balances["costs"], rel=0.01) and lost > 0
    e.books.check()


def test_no_borrowing_or_short_selling_of_shares(e):
    f = first_shop(e)
    assert e.trade_shares(f, -10) == 0
    e.sync(RealEvent("bill", 1, "expense", 1_999_990 * RM))
    with pytest.raises(ValueError):
        e.trade_shares(f, 100_000)


def test_new_companies_wait_for_a_listing(e):
    f = first_shop(e)
    e.age[f] = 3
    assert e.trade_shares(f, 100) == 0
    with pytest.raises(ValueError):
        e.buy_business(f)


# --- homes --------------------------------------------------------------------------
def test_a_home_can_be_bought_let_and_sold(e):
    k = for_sale(e)
    loan = e.largest_home_loan(k)
    with pytest.raises(ValueError):
        e.buy_home(k, loan + 1)
    e.buy_home(k, loan)
    assert e.owner[k] == PLAYER and e.accounts.mortgages[k] == loan
    e.run(8)
    assert e.ledger.balances["rent"] < 0 and e.ledger.balances["interest"] > 0
    for _ in range(60):
        if e.owner[k] == PLAYER:
            if not e.ask[k]:
                e.sell_home(k)
            e.run(1)
    assert e.owner[k] != PLAYER and e.ledger.balances["homes"] == 0 and e.ledger.balances["home_loans"] == 0


def test_the_bank_takes_a_home_after_a_year_without_payments(e):
    k = for_sale(e)
    e.buy_home(k, e.largest_home_loan(k))
    for _ in range(16):                                     # the player gives all cash away, with no real bill to blame
        cash = e.ledger.balances["cash"]
        e.ledger._post("given away", {"cash": -cash, "costs": cash})
        e.injected += cash
        e._let_homes = lambda: setattr(e, "player_rent", 0)
        if e.owner[k] == PLAYER:
            e.run(1)
    assert e.owner[k] == NOBODY and any("taken" in r for r, _ in e.ledger.entries)


# --- business -----------------------------------------------------------------------
def test_running_a_business(e):
    f = first_shop(e)
    need, cost = e.control_price(f)
    e.buy_business(f)
    assert e.shares_held(f) == e.p.shares // 2 + 1 == need
    assert e.ledger.balances["shares"] == cost
    e.businesses[f].price, e.businesses[f].keep_profit = 1.5, 1.0
    e.run(1)
    assert e.price[f] == pytest.approx(1.5 * e.unit_cost()[f], rel=0.1)
    assert e.dividend[f] == 0
    e.trade_shares(f, -100)
    assert f not in e.businesses                            # half or less is no longer control


def test_a_failed_company_takes_the_stake_and_nothing_else(e):
    f = first_shop(e)
    e.buy_business(f)
    e.businesses[f].price, e.businesses[f].pay = 0.3, 3.0
    others = e.ledger.balances["cash"]
    for _ in range(80):
        if f in e.businesses:
            e.run(1)
    assert f not in e.businesses and e.shares_held(f) == 0 and e.ledger.balances["shares"] == 0
    assert e.ledger.balances["cash"] >= others


# --- scenarios and accounts ---------------------------------------------------------
@pytest.mark.parametrize("name", PlayerEconomy.SCENARIOS)
def test_scenarios_keep_the_books_balanced_and_end(e, name):
    was = e.p
    e.scenario(name, months=3)
    e.run(4)
    assert e.p == was and not e.scenarios


def test_unknown_scenario(e):
    with pytest.raises(ValueError):
        e.scenario("the player wins")


def test_a_broken_ledger_is_noticed(e):
    e.ledger._post("wrong", {"cash": 5, "gains": -5})
    with pytest.raises(ArithmeticError):
        e.check_player()


def test_one_player_cannot_own_most_homes():
    e = PlayerEconomy(seed=3).run(300)
    e.join()
    e.sync(RealEvent("pay", 1, "income", 10**12))
    limit, bought = int(np.ceil(e.p.most_homes * e.owner.size)), 0
    for k in range(e.owner.size):
        try:
            e.buy_home(k)
            bought += 1
        except ValueError:
            continue
    assert bought == e.homes_held().size == limit


def test_money_paid_to_the_player_returns_to_circulation():
    e = PlayerEconomy(seed=3).run(300)
    e.join()
    e.injected -= 12_000_000       # as if rent of this size had been paid to the player
    before = e.returned
    e._recycle()
    assert e.returned - before == 1_000_000
    e.injected += 12_000_000
    e._recycle()
    assert e.returned < 1_000_000  # taken back once the gap has closed


def test_customers_leave_a_shop_that_asks_far_more():
    """The same shop with the same luck sells far less at three times cost than at 20% over cost, and only then do prices matter."""
    import copy

    from capitalworld_sim.ledger import RealEvent
    from capitalworld_sim.player import PlayerEconomy
    e = PlayerEconomy(seed=97301).run(360)
    e.join()
    assert e._seller_weights() is None
    e.sync(RealEvent("money", 1, "income", 10 ** 10))
    on = np.flatnonzero(e.listed_companies() & (e.staff()[:100] >= 4))
    f = int(on[np.argsort(e.share_price()[on])[on.size // 2]])
    e.buy_business(f)
    wanted = []
    for price in (1.2, 3.0):
        x = copy.deepcopy(e)
        x.businesses[f].price = price
        x.run(2)
        wanted.append(int(x.demand[f]))
        weight, run = x._seller_weights(), x.sellers == f
        assert (weight[~run] == 1).all() and (weight[run] > 0).all()
    assert wanted[1] < 0.3 * wanted[0]
