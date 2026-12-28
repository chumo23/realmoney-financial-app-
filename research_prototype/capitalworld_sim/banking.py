"""Stage 5a virtual economy: several banks that lend to each other and can fail.

The network and the way losses spread follow Gai and Kapadia (2010), doi:10.1098/rspa.2009.0410.
Bank clients differ in number and a bank fails when its net worth turns negative, as in Dosi,
Fagiolo, Napoletano, Roventini and Treibich (2015), doi:10.1016/j.jedc.2014.11.014. The rest is
marked ADAPTED. Nothing here is calibrated to a real country.
"""

from dataclasses import dataclass

import numpy as np

from .housing import HomeAccounts, HousingEconomy, HousingParams


@dataclass(frozen=True)
class BankingParams(HousingParams):
    several_banks: bool = True
    banks_open: int = 240             # month; one bank until then
    banks: int = 8                    # architecture: 5 to 10
    size_shape: float = 2.0           # UNCALIBRATED: Pareto shape of the number of clients
    interbank: float = 0.2            # Gai and Kapadia: share of a bank's assets lent to other banks
    partners: float = 3.0             # average number of banks each lends to; they study 0 to 10
    closing_cost: float = 0.1         # James (1991): direct expenses of closing a bank, share of its assets
    guarantee: bool = False           # the state covers other banks' losses, so failures cannot spread
    backstop: float = 0.35            # ADAPTED: once banks with this share of assets have failed within a year, the state does so
    capital_scale: float = 0.6        # multiplies every bank's capital target; gives about 5% of all assets (Gai and Kapadia use 4%)
    capital_glide: float = 60.0       # ADAPTED: months over which targets move there from the stage 4 level
    capital_spread: float = 0.0       # ADAPTED: spread of capital targets between banks, log standard deviation
    reopen_with: float = 1.0          # Dosi et al. (2015): a rescued bank must meet its capital requirement; share of target
    shut_months: int = 3              # UNCALIBRATED: a rescued bank makes no new loans for this long
    lend_floor: float = 0.5           # ADAPTED: below this share of its target a bank cuts business loans and stops home loans
    tax_pause: float = 0.1            # unemployment above which taxes do not rise
    move_bank: float = 0.05           # ADAPTED: monthly chance that a refused firm finds another bank


def split(total, weights):
    """Whole amounts in proportion to weights that add up to the total exactly."""
    w = np.maximum(np.asarray(weights, float), 0)
    w = w if w.sum() > 0 else np.ones_like(w)
    out = np.floor(total * (w / w.sum())).astype(np.int64)
    out[int(w.argmax())] += int(total) - int(out.sum())
    return out


class BankBooks(HomeAccounts):
    """Splits the banking system between banks. Every client, loan and home loan has one bank.

    What a bank owns and owes outside the system follows from its clients. Its net loans to other
    banks are what is left, so they sum to zero over all banks.
    """

    @classmethod
    def divide(cls, books, of_household, of_firm, of_home, count):
        books.__class__ = cls
        books.count, books.due = count, None
        books.of_household, books.of_firm, books.of_home = of_household, of_firm, of_home
        books.by = split(books.equity, books.own_loans() + 0.35 * books.own_mortgages())
        return books

    def total(self, index, values):
        return np.bincount(index, weights=values, minlength=self.count).astype(np.int64)

    def own_loans(self):
        return self.total(self.of_firm, self.loans)

    def own_mortgages(self):
        return self.total(self.of_home, self.mortgages)

    def own_deposits(self):
        return self.total(self.of_household, self.households + self.savings) + self.total(self.of_firm, self.firms)

    def bonds(self):
        """Government debt and base money, held in proportion to deposits."""
        return split(self.debt + self.issued, self.own_deposits())

    def outside_assets(self):
        return self.own_loans() + self.own_mortgages() + self.bonds()

    def net_lending(self):
        return self.own_deposits() + self.by - self.outside_assets()

    def shift(self, change):
        """Move value between banks. Nothing enters or leaves the system."""
        change = np.asarray(change, np.int64)
        if int(change.sum()):
            raise ValueError("a payment between banks does not balance")
        self.by = self.by + change

    def _credit(self, name, amount, vector):
        vector = np.asarray(vector, np.int64)
        if int(vector.sum()) != int(amount):
            raise ValueError(f"{name} does not balance between banks")
        self.by = self.by + vector

    def post(self, name, household_change=0, firm_change=0, issued=0, loans=0, equity=0, debt=0):
        bonds = self.own_deposits() if equity and name == "debt interest" else None
        super().post(name, household_change, firm_change, issued, loans, equity, debt)
        if not equity:
            return
        if name == "interest":
            v = self.total(self.of_firm, -np.asarray(firm_change))
        elif name == "failure: sale":
            v = np.zeros(self.count, np.int64)
            v[self.of_firm[int(np.flatnonzero(loans)[0])]] = equity
        elif name == "debt interest":
            v = split(equity, bonds)
        elif name in ("bank dividend", "bank rescue", "state repaid", "test loss"):
            v = self.due
        else:
            v = np.sign(equity) * split(abs(equity), np.abs(self.by))
        self._credit(name, equity, v)

    def home(self, name, cash=0, savings=0, mortgages=0, equity=0, issued=0):
        super().home(name, cash, savings, mortgages, equity, issued)
        if not equity:
            return
        if name == "mortgage payments":
            v = self.total(self.of_home, self.interest_by_home)
        elif name == "savings interest":
            v = -self.total(self.of_household, savings)
        elif name == "home sale":
            v = np.zeros(self.count, np.int64)
            v[self.of_home[self.home_sold]] = equity
        elif name in ("bank closing", "player home loan"):
            v = self.due
        else:
            v = np.sign(equity) * split(abs(equity), np.abs(self.by))
        self._credit(name, equity, v)

    def close_month(self):
        super().close_month()
        if int(self.by.sum()) != self.equity or int(self.net_lending().sum()):
            raise ArithmeticError("the banks' books do not add up to the banking system")


class BankingEconomy(HousingEconomy):
    COLUMNS = HousingEconomy.COLUMNS + ("banks_failed", "banks_failed_first", "failed_assets", "bank_cost", "weakest_bank",
                                        "interbank_share", "banks_not_lending", "state_repaid")

    def __init__(self, params=BankingParams(), seed=0, productivity=None):
        super().__init__(params, seed, productivity)
        self.fate = np.random.default_rng([seed, 6])
        self.banks_ready = False
        self.bank_news = (0, 0, 0.0, 0)
        self.repaid = 0
        self.for_machines = False
        self.past_failures = []

    # --- opening --------------------------------------------------------------------
    def open_banks(self):
        p, rng, books = self.p, self.fate, self.accounts
        n = p.banks
        size = np.minimum((1 - rng.random(n)) ** (-1 / p.size_shape), 8.0)
        size /= size.sum()
        pick = lambda count: rng.choice(n, count, p=size)
        of_household = pick(p.households)
        # Shops and makers are dealt out in turn so that every bank has business clients.
        of_firm = np.empty(p.firms, int)
        for kind in (np.arange(self.shops), np.arange(self.shops, p.firms)):
            of_firm[rng.permutation(kind)] = np.searchsorted(np.cumsum(size), (np.arange(kind.size) + rng.random()) / kind.size).clip(0, n - 1)
        of_home = of_household[np.maximum(self.owner, 0)]
        spread = np.exp(rng.normal(0, 1, n) * p.capital_spread)
        BankBooks.divide(books, of_household, of_firm, of_home, n)
        weight = self._weights() + 1.0
        self.last_scale = p.capital_scale * spread / float((spread * weight).sum() / weight.sum())
        self.target_scale = np.ones(n)
        links = rng.random((n, n)) < p.partners / max(n - 1, 1)
        links = np.triu(links, 1)
        self.links = links | links.T
        self.refused_by = np.zeros(n, np.int64)
        self.shut = np.zeros(n, int)
        self.state_stake = np.zeros(n, np.int64)
        self.banks_ready = True

    def _weights(self):
        """Capital target of each bank before its own scale: the stage 2 and stage 4 rules applied to its loans."""
        p, books = self.p, self.accounts
        return p.bank_capital * (books.own_loans() + p.home_weight * books.own_mortgages())

    def targets(self):
        return self._weights() * self.target_scale

    def claims(self):
        """Loans between banks, lender by borrower. Linked banks hold loans on each other, and
        banks with spare deposits fund those that lack them."""
        books, p = self.accounts, self.p
        assets = books.outside_assets().astype(float)
        each = p.interbank / (1 - p.interbank) * assets / np.maximum(self.links.sum(axis=1), 1)
        w = np.where(self.links, np.minimum(each[:, None], each[None, :]), 0.0)
        net = books.net_lending().astype(float)
        lend, need = np.maximum(net, 0), np.maximum(-net, 0)
        if lend.sum() > 0:
            w = w + np.outer(lend, need) / lend.sum()
        return w

    # --- lending --------------------------------------------------------------------
    def lending_capital(self):
        if not self.banks_ready:
            return super().lending_capital()
        # The limit per firm stays as before. Like the credit supply in Dosi et al. (2015), the total depends on the
        # bank's own net worth: it lends normally until much of its capital is gone and then ever less.
        p, books = self.p, self.accounts
        health = np.clip(books.by / np.maximum(p.lend_floor * self.targets(), 1), 0, 1)
        if self.for_machines:                      # a bank under rescue keeps payroll loans going, nothing else
            health = np.where(self.shut > 0, 0, health)
        return (health * p.bank_capital * float(books.loans.sum()))[books.of_firm]

    def _invest(self):
        self.for_machines = True
        super()._invest()
        self.for_machines = False

    def _note_refusals(self, refused):
        if self.banks_ready:
            books = self.accounts
            self.refused_by += books.total(books.of_firm, refused)
            hit = np.flatnonzero(refused > 0)
            go = hit[self.fate.random(hit.size) < self.p.move_bank]
            if go.size:
                books.of_firm[go] = int((books.by / np.maximum(self.targets(), 1)).argmax())

    def home_credit(self, h):
        if not self.banks_ready:
            return 1
        return int(self.lending[self.accounts.of_household[h]])

    def _transfer(self, k, h, price, invest):
        done = super()._transfer(k, h, price, invest)
        if done and self.banks_ready:
            self.accounts.of_home[k] = self.accounts.of_household[h]
        return done

    def bank_surplus(self):
        if not self.banks_ready:
            return super().bank_surplus()
        extra = np.where(self.refused_by == 0, np.maximum(self.accounts.by - np.ceil(self.targets()).astype(np.int64), 0), 0)
        self.refused_by[:] = 0
        # ADAPTED: a rescued bank first pays back the state, as after most real rescues.
        back = np.minimum(extra, self.state_stake)
        if back.any():
            self.accounts.due = -back
            self.accounts.post("state repaid", equity=-int(back.sum()), debt=-int(back.sum()))
            self.state_stake -= back
        extra = extra - back
        self.repaid = int(back.sum())
        self.accounts.due = -extra
        return int(extra.sum())

    def _government(self, gross, share, has_job):
        """Taxes do not rise in a deep slump. Dosi et al. (2015) find that budget rules without such an escape
        clause make crises worse. The 10% threshold is UNCALIBRATED."""
        before = self.tax, self.benefit_share
        super()._government(gross, share, has_job)
        if self.banks_ready and 1 - has_job.mean() > self.p.tax_pause:
            self.tax, self.benefit_share = min(self.tax, before[0]), min(self.benefit_share, before[1])

    # --- failures -------------------------------------------------------------------
    def _settle_banks(self):
        """A bank worth less than nothing closes. Other banks that lent to it bear its losses first,
        which can bring them down too. The state covers the rest and reopens it with new capital."""
        if not self.banks_ready:
            return super()._settle_banks()
        p, books = self.p, self.accounts
        part = min((self.month - p.banks_open) / p.capital_glide, 1.0)
        self.target_scale = 1 + part * (self.last_scale - 1)
        # Interest between banks at the policy rate.
        pay = np.trunc(books.net_lending() * self.policy / 12).astype(np.int64)
        pay[int(np.abs(pay).argmax())] -= int(pay.sum())
        books.shift(pay)
        claims, assets = self.claims(), books.outside_assets()
        recent = sum(self.past_failures[-11:])
        failed, first = np.zeros(p.banks, bool), 0
        while True:
            new = np.flatnonzero((books.by < 0) & ~failed)
            if not new.size:
                break
            first = first or new.size
            failed[new] = True
            for j in new:
                cost = int(p.closing_cost * assets[j])
                if cost:                                 # paid to those who wind it up, into their savings
                    books.due = -cost * (np.arange(p.banks) == j)
                    books.home("bank closing", 0, split(cost, books.households), 0, -cost)
                owed = np.where(np.arange(p.banks) == j, 0, claims[:, j])
                covered = p.guarantee or recent + assets[failed].sum() / max(assets.sum(), 1) > p.backstop
                bail_in = 0 if covered else int(min(-books.by[j], owed.sum()))
                if bail_in:
                    move = -split(bail_in, owed)
                    move[j] += bail_in
                    books.shift(move)
        floor = (self.targets() * p.reopen_with).astype(np.int64)
        gap = np.where(failed, np.maximum(floor - books.by, 0), 0)
        self.bailout = int(gap.sum())
        if self.bailout:
            books.due = gap
            self.state_stake += gap
            books.post("bank rescue", equity=self.bailout, debt=self.bailout)
        self.shut = np.where(failed, p.shut_months, np.maximum(self.shut - 1, 0))
        self.lending = (books.by >= p.lend_floor * self.targets()) & (self.shut == 0)
        self.bank_news = int(failed.sum()), int(first), float(assets[failed].sum() / max(assets.sum(), 1)), self.bailout
        self.past_failures.append(self.bank_news[2])
        self.failed_banks = np.flatnonzero(failed)

    # --- the month ------------------------------------------------------------------
    def step(self):
        super().step()
        if self.homes_ready and not self.banks_ready and self.p.several_banks and self.month >= self.p.banks_open:
            self.open_banks()
            self.lending = np.ones(self.p.banks, bool)
        if not self.banks_ready:
            row = (np.nan,) * 8
        else:
            books, (count, first, share, cost) = self.accounts, self.bank_news
            assets = float(books.outside_assets().sum())
            claims = float(self.claims().sum())
            row = (count, first, share, cost / (12 * float(self.year_income.sum())), float((books.by / np.maximum(self.targets(), 1)).min()),
                   claims / (assets + claims), int((~self.lending).sum()),
                   self.repaid / (12 * float(self.year_income.sum())))
        self.history[-1] = self.history[-1] + row
