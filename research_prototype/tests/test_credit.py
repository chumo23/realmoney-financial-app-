import numpy as np
import pytest

from capitalworld_sim.credit import BankAccounts, CreditEconomy, CreditParams, loan_rate

SMALL = CreditParams(households=220, firms=25, makers=3)


def test_books_balance_and_seed_repeats():
    a, b = (CreditEconomy(SMALL, seed=3).run(36) for _ in range(2))     # checks run inside every month
    assert np.array_equal(np.array(a.history), np.array(b.history), equal_nan=True)
    books = a.accounts
    assert books.households.sum() + books.firms.sum() + books.equity == books.loans.sum() + books.debt + books.issued


def test_no_unexplained_money_at_the_start():
    assert abs(CreditEconomy(SMALL, seed=1).accounts.issued) < SMALL.households


def test_a_loan_creates_a_deposit_and_repayment_removes_it():
    books = BankAccounts(np.array([10]), np.array([0, 5]), equity=0)
    books.post("new loans", 0, np.array([7, 0]), loans=np.array([7, 0]))
    assert books.firms.tolist() == [7, 5]
    books.post("repayment", 0, np.array([-7, 0]), loans=np.array([-7, 0]))
    assert books.firms.tolist() == [0, 5] and books.loans.sum() == 0
    with pytest.raises(ValueError):
        books.post("free money", 0, np.array([1, 0]))


def test_safe_loan_costs_the_marked_up_policy_rate_and_risk_costs_more():
    safe = loan_rate(0.003, 0.017, 1.2, 1e6)
    assert safe == pytest.approx(1.2 * 0.003)
    assert loan_rate(0.003, 0.017, 1.2, 50) > loan_rate(0.003, 0.017, 1.2, 200) > safe


def test_failed_firm_loses_its_debt_and_the_bank_bears_the_loss():
    e = CreditEconomy(SMALL, seed=2).run(6)
    e.book[0], e.stock[0] = 0, 0
    e.accounts.loans[0] += 10**9            # a debt it can never carry
    e.accounts.equity += 0
    e.accounts.issued -= 10**9
    e.accounts._open()
    before = e.accounts.equity
    e.unpaid = np.zeros(SMALL.firms, bool)
    e._failures()
    assert e.failed == 1 and e.accounts.loans[0] == 0 and e.accounts.equity < before
    e.accounts.close_month()


def test_no_job_without_a_machine():
    e = CreditEconomy(SMALL, seed=2).run(3)
    e.machines[:e.shops] = e.staff()[:e.shops] * e.place
    e.dismiss[:] = False
    e.stock[:] = 0
    e._plan_production()
    assert not e.vacancy[:e.shops].any()


def test_benefits_reach_only_people_without_work():
    e = CreditEconomy(SMALL, seed=2).run(2)
    e.employer[:5] = -1
    e._pay()
    assert (e.benefits[:5] > 0).all() and (e.benefits[e.employer >= 0] == 0).all()
