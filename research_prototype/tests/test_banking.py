import numpy as np
import pytest

from capitalworld_sim.banking import split
from capitalworld_sim.housing import HousingEconomy, HousingParams
from capitalworld_sim.innovation import GrowingEconomy, GrowthParams

EARLY = dict(homes_open=40, banks_open=40, research_open=40, capital_glide=1.0, open_month=40)


def make(seed=3, months=60, **kw):
    return GrowingEconomy(GrowthParams(**(EARLY | kw)), seed).run(months)


@pytest.fixture(scope="module")
def world():
    return make()


def hit(e, bank, size):
    books = e.accounts
    loss = -int(size) * (np.arange(books.count) == bank)
    books.due = loss
    books.post("test loss", issued=int(loss.sum()), equity=int(loss.sum()))


def test_split_adds_up():
    assert split(101, [1, 1, 1]).sum() == 101
    assert split(7, [0, 0]).sum() == 7


def test_banks_add_up_to_the_system(world):
    b = world.accounts
    assert b.by.sum() == b.equity
    assert b.own_loans().sum() == b.loans.sum() and b.own_mortgages().sum() == b.mortgages.sum()
    assert b.net_lending().sum() == 0
    assert (b.own_deposits() + b.by == b.outside_assets() + b.net_lending()).all()


def test_unbalanced_payment_between_banks_is_refused(world):
    with pytest.raises(ValueError):
        world.accounts.shift(np.arange(world.p.banks))


def test_claims_match_net_lending(world):
    w = world.claims()
    assert np.allclose(w.sum(axis=1) - w.sum(axis=0), world.accounts.net_lending(), atol=1.0)
    assert (np.diag(w) == 0).all() and w.min() >= 0


def failure(**kw):
    e = make(**kw)
    j = int(e.accounts.outside_assets().argmax())
    hit(e, j, e.accounts.by[j] + 0.1 * e.accounts.outside_assets()[j])
    before = e.accounts.by.copy()
    debt = e.accounts.debt
    e.bailout = 0
    e._settle_banks()
    return e, j, before, debt


def test_lenders_bear_the_loss_first():
    e, j, before, debt = failure()
    assert j in e.failed_banks
    others = np.arange(e.p.banks) != j
    assert e.accounts.by[others].min() < before[others].max()
    assert (e.accounts.by[others] < before[others]).any()
    assert e.accounts.by.sum() == e.accounts.equity
    assert e.accounts.by[j] >= 0


def test_state_steps_in_when_a_crisis_is_system_wide():
    # With the threshold at zero, the first failure already counts as system-wide.
    assert list(failure(backstop=0.0)[0].failed_banks) == [failure(backstop=0.0)[1]]
    assert len(failure(backstop=0.35)[0].failed_banks) <= len(failure(backstop=1.0)[0].failed_banks)


def test_state_guarantee_stops_the_spread():
    e, j, before, debt = failure(guarantee=True)
    assert list(e.failed_banks) == [j]
    assert e.accounts.debt - debt == e.bailout > 0


def test_rescued_bank_stops_new_loans_for_a_while():
    e, j, *_ = failure(guarantee=True)
    client = int(np.flatnonzero(e.accounts.of_household == j)[0])
    assert e.home_credit(client) == 0
    e.for_machines = True
    firm = np.flatnonzero(e.accounts.of_firm == j)
    assert (e.lending_capital()[firm] == 0).all()
    e.for_machines = False
    assert (e.lending_capital()[firm] > 0).all()              # payroll loans go on


def test_rescued_bank_pays_the_state_back():
    e = make()
    e.state_stake[0] = 50
    e.accounts.due = np.zeros(e.p.banks, np.int64)
    e.refused_by[:] = 0
    e.accounts._credit("test", 0, np.zeros(e.p.banks, np.int64))
    e.target_scale = np.zeros(e.p.banks)
    debt = e.accounts.debt
    e.bank_surplus()
    assert e.state_stake[0] == 0 and debt - e.accounts.debt == 50


def test_switched_off_leaves_stage_4_unchanged():
    a = GrowingEconomy(GrowthParams(homes_open=30, several_banks=False, innovation=False), 5).run(60)
    b = HousingEconomy(HousingParams(homes_open=30), 5).run(60)
    assert np.array_equal(a.series("output"), b.series("output")) and np.array_equal(a.series("home_price"), b.series("home_price"), equal_nan=True)


def test_same_seed_gives_same_world():
    a, b = make(7), make(7)
    assert a.history[-1] == b.history[-1]


def test_no_research_no_growth():
    assert make(innovation=False).series("productivity")[-1] == 1
    assert make(research=0.0, months=70).series("productivity")[-1] == 1


def test_better_machines_raise_output_per_worker():
    e = make()
    shop = int(e.machines[: e.shops].argmax())
    before = e.tech[shop]
    e.saves_use[0] = 2.0
    e._installed(shop, e.shops, int(e.machines[shop]))
    assert before < e.tech[shop] < 2.0


def test_buyers_weigh_price_against_labour_saved():
    e = make()
    makers = np.array([e.shops, e.shops + 1])
    e.price[makers] = e.price[makers].mean()
    e.saves_use[:2] = 1.0, 1.2
    score = e.maker_score(makers, 0)
    assert score[1] < score[0]


def test_backlogged_makers_raise_pay_until_it_is_average():
    e = make()
    s = e.shops
    e.wage[s:] = int(e.wage[:s].mean() * 0.5)
    e.orders[:] = 1e12
    e.vacancy[:] = False
    before = e.wage[s:].copy()
    e._set_wages()
    assert (e.wage[s:] > before).all()
    e.wage[s:] = int(e.wage[:s].max() * 2)
    e.vacancy[:] = False
    before = e.wage[s:].copy()
    e.tech_levels = [1.0]
    e._set_wages()
    assert (e.wage[s:] <= before).all()


def test_sold_out_small_shop_buys_machines_for_one_more_worker():
    e = make()
    shop = int(np.flatnonzero(e.is_shop & (e.staff() > 0) & (e.staff() < 5))[0])
    e.blocked = np.arange(e.p.firms) == shop
    room = e._room_to_grow()
    assert room[shop] == e.place[shop] and room.sum() == e.place[shop]
    e.growing = False
    assert np.all(np.asarray(e._room_to_grow()) == 0)
