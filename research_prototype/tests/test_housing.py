import numpy as np
import pytest

from capitalworld_sim.equity import EquityParams, ShareEconomy
from capitalworld_sim.housing import HousingEconomy, HousingParams, largest_loan, payment


@pytest.fixture(scope="module")
def world():
    return HousingEconomy(HousingParams(homes_open=60), 3).run(130)


def test_payment_clears_the_loan_exactly():
    debt, rate = 100_000.0, 0.06
    pay = payment(debt, rate, 300)
    for _ in range(300):
        debt = debt * (1 + rate / 12) - pay
    assert abs(debt) < 1e-4
    assert largest_loan(pay, rate, 300) == pytest.approx(100_000)
    assert payment(1200.0, 0.0, 12) == 100


def test_bank_balance_holds_every_month(world):
    b = world.accounts
    money = b.households.sum() + b.firms.sum() + b.savings.sum() + b.equity
    assert money == b.loans.sum() + b.mortgages.sum() + b.debt + b.issued
    assert b.savings.min() >= 0 and b.mortgages.min() >= 0


def test_unbalanced_home_payment_is_refused(world):
    with pytest.raises(ValueError):
        world.accounts.home("free money", 1)


def test_nobody_lives_in_two_homes_and_no_home_holds_two(world):
    living = world.home[world.home >= 0]
    assert living.size == np.unique(living).size
    let = np.flatnonzero(world.tenant >= 0)
    assert np.array_equal(world.home[world.tenant[let]], let)
    others = np.flatnonzero(world.home >= 0)
    owners = world.owner[world.home[others]] == others
    assert (world.tenant[world.home[others[~owners]]] == others[~owners]).all()


def test_same_seed_gives_same_homes():
    a, b = (HousingEconomy(HousingParams(homes_open=24), 5).run(60) for _ in range(2))
    assert np.array_equal(a.series("home_price"), b.series("home_price"), equal_nan=True)


def test_closed_home_market_leaves_stage_3_unchanged():
    a = HousingEconomy(HousingParams(homes_open=9999), 5).run(60)
    b = ShareEconomy(EquityParams(), 5).run(60)
    assert np.array_equal(a.series("output"), b.series("output"))


def test_loans_respect_the_limits():
    e = HousingEconomy(HousingParams(homes_open=36), 4).run(35)
    facts = []
    for _ in range(36):
        e.step()
        facts += getattr(e, "loan_facts", [])
    assert facts and max(f[0] for f in facts) <= 0.9 + 1e-9
    assert max((f[0] for f in facts if f[2]), default=0) <= 0.75 + 1e-9


def test_bank_takes_home_after_missed_payments_and_bears_the_loss():
    e = HousingEconomy(HousingParams(homes_open=36), 4).run(60)
    b, size = e.accounts, e.home.size
    k = next(int(e.home[h]) for h in range(size) if e.home[h] >= 0 and e.owner[e.home[h]] == h and b.mortgages[e.home[h]] > 0)
    owner = int(e.owner[k])
    buyer = (owner + 1) % size
    # The owner's money moves to the next household, so the next payment is missed.
    move = (np.arange(size) == buyer).astype(np.int64) - (np.arange(size) == owner)
    b.home("test move", move * b.households[owner], move * b.savings[owner])
    e.owner[(e.owner == owner) & (np.arange(e.owner.size) != k)] = buyer      # and no rent comes in
    e.missed[k], e.taken, e.losses, e.from_hand = e.p.patience, 0, 0, 0
    e._pay_homes()
    assert e.owner[k] == -1 and e.ask[k] > 0 and e.home[owner] == -1
    b.home("test gift", 0, (np.arange(size) == buyer) * 10**6, equity=-(10**6))
    debt, equity = int(b.mortgages[k]), b.equity
    assert e._transfer(k, buyer, 10**6, False)
    assert e.losses == debt - 10**6 and b.equity == equity - e.losses
    b.close_month()


def test_crises_and_savings_interest_move_no_net_money():
    e = HousingEconomy(HousingParams(homes_open=36, crisis=0.5), 6).run(60)
    books = e.accounts
    cash, saved = int(books.households.sum()), int(books.savings.sum())
    e._crises()
    assert (e.trouble > 0).any()
    assert int(books.households.sum()) == cash and int(books.savings.sum()) == saved
    assert books.households.min() >= 0 and books.savings.min() >= 0


def test_tenant_who_comes_to_own_the_home_does_not_keep_the_lease():
    e = HousingEconomy(HousingParams(homes_open=24, leave_years=1 / 12), 6).run(30)      # everyone leaves every month
    k = int(np.flatnonzero(e.tenant >= 0)[0])
    h = int(e.tenant[k])
    e.owner[k] = h
    e._renew()
    assert e.home[h] == -1 and e.tenant[k] == -1
