"""Stage 2 virtual economy: machines, bank loans, failures, government and central bank.

Extends the stage 1 economy. Credit, investment and failure rules follow Assenza, Delli Gatti
and Grazzini (2015), doi:10.1016/j.jedc.2014.07.001, with quarterly values turned into monthly
ones. The policy rate follows Taylor (1993) with smoothing. The rest is marked ADAPTED.
Nothing here is calibrated to a real country.
"""

from dataclasses import dataclass

import numpy as np

from .economy import DAYS, GOOD, START_PRICE, Accounts, Economy, EconomyParams, _sum_by


@dataclass(frozen=True)
class CreditParams(EconomyParams):
    firms: int = 110                  # shops plus machine makers
    makers: int = 10
    spending_rule: str = "caiani"
    income_memory: float = 0.96 ** (1 / 3)
    income_share: float = 0.38581     # Caiani et al. (2016), Table 1
    wealth_share: float = 0.25 / 3    # the same, quarterly value divided by three
    # Machines and investment, Assenza et al. (2015), quarterly values divided by three
    machine_months: float = 9.0       # months of one worker's output embodied in one work place
    wear: float = 1 / 60              # Caiani et al. (2016), 20 quarters of life
    invest_chance: float = 1.0        # ADAPTED: every shop reviews its machines monthly
    adjust: float = 0.5               # share of the gap to the wanted machines closed per purchase
    target_use: float = 0.85
    invest_rule: str = "assenza"
    profit_weight: float = 0.01       # Caiani et al. (2016), growth per quarter
    use_weight: float = 0.02
    normal_profit: float = 0.04345    # per quarter
    normal_cost: bool = True          # spread interest over normal output, so slumps squeeze profit
    fixed_wear: bool = True           # machines age even when idle
    # Markup pricing, Caiani et al. (2016), each firm on average once a quarter
    markup_spread: float = 0.0094 ** 0.5
    stock_aim: float = 0.3            # months of sales, 0.1 of a quarter
    use_memory: float = 0.5 ** (1 / 3)
    makers_visited: int = 2
    # Credit, Assenza et al. (2015)
    repay: float = 0.05 / 3
    loan_markup: float = 1.2
    risk_limit: float = 0.002
    credit: bool = True
    # ADAPTED
    rate_response: float = 0.25       # Chirinko, Fazzari and Meyer (1999), capital and its user cost
    min_worth: float = 0.05            # no dividend that leaves net worth below this share of assets
    bank_capital: float = 0.2         # equity the bank keeps, as a share of loans
    resale: float = 0.5               # price of a failed firm's machines
    skill_spread: float = 0.2         # spread of shops' productivity, as a log standard deviation
    skill_memory: float = 0.8         # share of a productivity gap left after a year
    unpaid_fails: bool = True         # a firm that cannot pay wages, interest or repayments in full fails
    layoffs: float = 1.0              # share of staff who lose their jobs when a firm fails
    maker_buffer: float = 3.0         # months of pay that machine makers keep, as orders are irregular
    maker_memory: float = 0.9         # smoothing of irregular machine orders
    # Government: benefit share from Dosi et al. (2010); tax rule ADAPTED
    benefit: float = 0.4
    tax_memory: float = 120.0         # months over which taxes catch up with benefit costs
    debt_correction: float = 0.002
    debt_months: float = 2.9         # government debt aimed at, in months of household income
    max_tax: float = 0.5
    # Central bank, yearly rates, Taylor (1993)
    neutral: float = 0.02
    target_inflation: float = 0.02
    on_inflation: float = 1.5
    on_output: float = 0.5
    smoothing: float = 0.8            # per quarter
    fixed_rate: float | None = None


class BankAccounts(Accounts):
    """Deposits are owed by the bank. Deposits + bank equity = loans + government debt + base money."""

    def __init__(self, household_cash, firm_cash, equity):
        self.loans = np.zeros(firm_cash.size, np.int64)
        self.equity, self.debt = int(equity), 0
        super().__init__(household_cash, firm_cash)
        self.issued += self.equity

    def _open(self):
        super()._open()
        if hasattr(self, "loans"):
            self.opening += (self.loans.copy(), self.equity, self.debt)
            self.other = [0, 0, 0]

    def post(self, name, household_change=0, firm_change=0, issued=0, loans=0, equity=0, debt=0):
        h = np.broadcast_to(np.asarray(household_change, np.int64), self.households.shape)
        f = np.broadcast_to(np.asarray(firm_change, np.int64), self.firms.shape)
        lent = np.broadcast_to(np.asarray(loans, np.int64), self.loans.shape)
        if int(h.sum()) + int(f.sum()) + equity != issued + int(lent.sum()) + debt:
            raise ValueError(f"{name} does not balance")
        self.households += h
        self.firms += f
        self.loans += lent
        self.equity += int(equity)
        self.debt += int(debt)
        self.issued += issued
        old = self.flows.get(name, (0, 0))
        self.flows[name] = (old[0] + h, old[1] + f)
        self.other = [self.other[0] + lent, self.other[1] + int(equity), self.other[2] + int(debt)]

    def close_month(self):
        for now, start, side in ((self.households, self.opening[0], 0), (self.firms, self.opening[1], 1)):
            if not np.array_equal(now, start + sum((f[side] for f in self.flows.values()), 0)):
                raise ArithmeticError("a balance does not match its recorded flows")
            if now.min() < 0:
                raise ArithmeticError("an account is overdrawn")
        if (not np.array_equal(self.loans, self.opening[2] + self.other[0]) or self.loans.min() < 0
                or self.equity != self.opening[3] + self.other[1] or self.debt != self.opening[4] + self.other[2]):
            raise ArithmeticError("the bank's or the government's books do not match their flows")
        deposits = int(self.households.sum() + self.firms.sum())
        if deposits + self.equity != int(self.loans.sum()) + self.debt + self.issued:
            raise ArithmeticError("the bank's balance sheet does not balance")
        self._open()


def loan_rate(policy, repay, markup, months):
    """Monthly rate that covers expected losses when a firm is expected to survive `months`."""
    survive = (1 - (1 - repay) ** (months + 1)) / repay
    return markup * ((1 + policy / repay) / survive - repay)


class CreditEconomy(Economy):
    COLUMNS = Economy.COLUMNS + ("investment", "failures", "loans", "loan_rate", "policy_rate", "bank_equity",
                                 "gov_debt", "leverage", "refused", "tax", "machines", "bailout", "machine_output", "shop_failures")

    def __init__(self, params=CreditParams(), seed=0, productivity=None):
        super().__init__(params, seed, productivity)
        p, rng, F = params, self.rng, params.firms
        self.shops = F - p.makers
        if p.sellers >= self.shops:
            raise ValueError("each household needs fewer sellers than there are shops")
        self.sellers = rng.random((p.households, self.shops)).argsort(axis=1)[:, :p.sellers]
        self.place = round(p.machine_months * DAYS * p.output_per_worker * GOOD)   # machines per work place
        # Makers only replace worn machines at first, so they start with fewer workers.
        makers_staff = round(p.households * p.wear * p.machine_months / (1 + p.wear * p.machine_months))
        size = np.r_[np.full(self.shops, (p.households - makers_staff) / self.shops), np.full(p.makers, makers_staff / p.makers)]
        self.employer = rng.permutation(np.searchsorted(np.cumsum(size), np.arange(p.households) + 0.5))
        self.employer = np.minimum(self.employer, F - 1)
        self.demand = self.staff() * self.output * DAYS
        self.stock = self.demand * 6 // 10
        self.is_shop = np.arange(F) < self.shops
        self.used = np.where(self.is_shop, self.staff() * self.place, 0).astype(float)
        self.machines = np.round(self.used / p.target_use).astype(np.int64)
        self.book = self.machines * START_PRICE // GOOD        # value at cost less wear
        self.month = 0
        self.markup = np.full(F, 0.15)
        self.cash_flow = np.zeros(F)
        self.base_output = self.output.copy()
        self.skill = np.where(self.is_shop, rng.normal(0, 1, F) * p.skill_spread, 0.0)
        self.inflation = p.target_inflation
        self.policy = p.fixed_rate if p.fixed_rate is not None else p.neutral + p.target_inflation
        self.tax = 0.0
        self.benefit_share = 0.0
        self.odds = np.array([-8.0, 6.0])                      # first guess of failure odds by leverage
        self.seen = []
        # Loans start at half the value of machines, matched by the deposits they once created.
        base = self.accounts
        loans = self.book // 2 if p.credit else 0 * self.book
        equity = int(p.bank_capital * loans.sum()) or int(p.bank_capital * self.book.sum() / 2)
        firm_cash = np.round(np.where(self.is_shop, 0.5, p.maker_buffer) * self.wage * self.staff()).astype(np.int64)
        debt = int(p.debt_months * (self.wage * self.staff()).sum())
        deposits = max(int(loans.sum()) + debt - equity - int(firm_cash.sum()), 0) // p.households
        self.accounts = BankAccounts(np.full(p.households, deposits), firm_cash, equity)
        self.accounts.loans += loans
        self.accounts.debt = debt
        self.accounts.issued = int(self.accounts.households.sum() + firm_cash.sum()) + equity - int(loans.sum()) - debt
        self.accounts._open()
        self.rates = np.full(F, self.policy / 12 * p.loan_markup)
        # Start prices where they cover full cost, so firms do not open with losses.
        self.price = np.round(self.price / self.price.mean() * 1.08 * self.unit_cost()).astype(np.int64)
        self.net_worth = self._worth()

    # --- values ---------------------------------------------------------------------
    def machine_price(self):
        return float(np.average(self.price[self.shops:], weights=self.stock[self.shops:] + 1))

    def _worth(self):
        books = self.accounts
        goods = np.minimum(self.unit_labour(), self.price) * self.stock / GOOD
        return books.firms + self.book + goods - books.loans

    def unit_labour(self):
        return self.wage * GOOD / (DAYS * self.output)

    def unit_cost(self):
        """Labour, machine wear and interest per unit, at the target rate of machine use."""
        labour = self.unit_labour()
        if not hasattr(self, "rates"):
            return labour
        per_worker = self.p.wear * self.place * self.machine_price() / GOOD
        places = np.maximum(self.p.target_use * self.machines / self.place, 1) if self.p.normal_cost else np.maximum(self.staff(), 1)
        interest = self.rates * self.accounts.loans / places
        return labour + np.where(self.is_shop, per_worker + np.minimum(interest, self.wage), 0) * GOOD / (DAYS * self.output)

    def failure_odds(self, leverage):
        return 1 / (1 + np.exp(-(self.odds[0] + self.odds[1] * leverage)))

    # --- start of month -------------------------------------------------------------
    def _plan_production(self):
        super()._plan_production()
        # No work place, no new job.
        blocked = self.vacancy & self.is_shop & ((self.staff() + 1) * self.place > self.machines)
        self.vacancy &= ~blocked
        self.blocked = blocked
        self.staffed_months[blocked] = 0       # still short of workers, so no reason to cut pay

    def _markup_prices(self):
        """Price is a markup on labour cost. The markup rises when stock is short and falls when it is ample."""
        p, rng = self.p, self.rng
        step = np.abs(rng.normal(0, p.markup_spread, p.firms))
        turn = rng.random(p.firms) < 1 / 3
        self.markup = self.markup * np.where(turn, np.where(self.stock < p.stock_aim * self.demand, 1 + step, 1 - step), 1)
        return np.where(turn, (1 + self.markup) * self.unit_labour(), self.price)

    def _wanted_machines(self, dear):
        """Replacement plus growth that follows profit and machine use (Caiani et al., 2016)."""
        p = self.p
        value = np.maximum(self.book, 1)
        profit = 3 * self.cash_flow / value
        use = np.minimum(self.staff() * self.place / np.maximum(self.machines, 1), 1)
        growth = p.profit_weight * np.clip((profit - p.normal_profit) / p.normal_profit, -5, 5)
        growth += p.use_weight * (use - p.target_use) / p.target_use
        growth += self.sales_trend()
        moves = self.is_shop & (self.rng.random(p.firms) < 1 / 3)
        size = np.maximum(self.machines, self.place)
        return np.where(moves, (growth + 3 * p.wear) * size * dear, 0)

    def _borrow(self, need):
        """Lend what the bank's risk limit allows. Returns the amount lent to each firm."""
        p, books = self.p, self.accounts
        if not p.credit or need.max() <= 0:
            self.refused += int(need.sum())
            return np.zeros_like(need)
        after = books.loans + need
        leverage = np.clip(after / np.maximum(self._worth() + after, 1), 0, 1)
        leverage = np.where(self._worth() <= 0, 1, leverage)
        odds = self.failure_odds(leverage)
        room = np.floor(p.risk_limit * self.lending_capital() / odds - books.loans)
        lent = np.clip(need, 0, np.maximum(room, 0)).astype(np.int64)
        new = loan_rate(self.policy / 12, p.repay, p.loan_markup, 1 / odds)
        self.rates = np.where(lent > 0, (self.rates * books.loans + new * lent) / np.maximum(books.loans + lent, 1), self.rates)
        books.post("new loans", 0, lent, loans=lent)
        self.refused += int((need - lent).sum())
        self._note_refusals(need - lent)
        return lent

    def _invest(self):
        p, rng, books = self.p, self.rng, self.accounts
        self.used = p.use_memory * self.used + (1 - p.use_memory) * np.where(self.is_shop, self.staff() * self.place, 0)
        moves = self.is_shop & (rng.random(p.firms) < p.invest_chance)
        # Dearer borrowing makes firms keep less spare capacity.
        yearly = 12 * p.wear + np.maximum(self.policy * p.loan_markup - self.inflation, -0.04)
        normal = 12 * p.wear + p.neutral * p.loan_markup
        dear = (yearly / normal) ** -p.rate_response
        if p.invest_rule == "caiani":
            want = self._wanted_machines(dear)
        else:
            gap = (self.used + self._room_to_grow()) / p.target_use * dear - self.machines
            want = np.where(moves, p.adjust * gap + p.wear / p.invest_chance * self.used, 0)
        want = self._owner_orders(np.maximum(want, 0)).astype(np.int64)
        orders = np.zeros(p.firms, np.int64)
        self.invested = 0
        if want.any():
            cost = np.ceil(want * self.price[self.shops:].mean() / GOOD).astype(np.int64)
            spare = np.maximum(books.firms - np.round(p.buffer * self.wage * self.staff()).astype(np.int64), 0)
            lent = self._borrow(np.maximum(cost - spare, 0))
            budget = np.minimum(cost, spare + lent)
            for f in rng.permutation(np.flatnonzero(want)):
                visit = self.shops + rng.choice(p.makers, min(p.makers_visited, p.makers), replace=False)
                left, money = int(want[f]), int(budget[f])
                for k in visit[self.maker_score(visit, f).argsort()]:
                    ask = min(left, money * GOOD // int(self.price[k]))
                    orders[k] += ask
                    got = min(ask, int(self.stock[k]))
                    paid = got * int(self.price[k]) // GOOD
                    change = np.zeros(p.firms, np.int64)
                    change[f], change[k] = -paid, paid
                    books.post("machines", 0, change)
                    self.income[k] += paid
                    self.stock[k] -= got
                    self.sold += got
                    self._installed(f, k, got)
                    self.machines[f] += got
                    self.book[f] += paid
                    self.invested += got
                    left, money = left - got, money - paid
        k = self.shops
        self.orders = p.maker_memory * self.orders + (1 - p.maker_memory) * orders[k:]

    # --- end of month ---------------------------------------------------------------
    def _pay(self):
        p, books = self.p, self.accounts
        staff, has_job = self.staff(), self.employer >= 0
        # Interest and repayment come first, as far as cash allows.
        charged = np.ceil(self.rates * books.loans).astype(np.int64)
        interest = np.minimum(charged, books.firms)
        books.post("interest", 0, -interest, equity=int(interest.sum()))
        bill = self.wage * staff
        due = np.ceil(p.repay * books.loans).astype(np.int64)
        self._borrow(np.maximum(bill + due - books.firms, 0))
        repaid = np.clip(books.firms - bill, 0, due)
        books.post("repayment", 0, -repaid, loans=-repaid)
        affordable = books.firms // np.maximum(staff, 1)
        self.pay_cuts = int(((affordable < self.wage) & (staff > 0)).sum())
        paid = np.minimum(self.wage, affordable)
        self.unpaid = (repaid < due) | (interest < charged) | (paid < self.wage) & (staff > 0)
        gross = np.where(has_job, paid[self.employer], 0)
        books.post("wages", gross, -paid * staff)
        wear = np.where(self.is_shop, self.machines if p.fixed_wear else np.minimum(staff * self.place, self.machines), 0) * p.wear
        worn = np.floor(wear).astype(np.int64)
        lost = np.floor(self.book * (worn / np.maximum(self.machines, 1))).astype(np.int64)
        self.machines -= worn
        self.book -= lost
        self.profit = self.income - interest - paid * staff - lost
        flow = self.income - interest - paid * staff - repaid
        self.cash_flow += (flow - self.cash_flow) / 3
        keep = np.ceil(np.where(self.is_shop, p.buffer, p.maker_buffer) * self.wage * staff).astype(np.int64)
        # Owners receive all spare cash, as in stage 1, unless that would leave the firm too indebted.
        safe = np.floor(self._worth() - p.min_worth / (1 - p.min_worth) * books.loans).astype(np.int64)
        dividend = np.maximum(0, np.minimum(books.firms - keep, safe))
        dividend = self._owner_payout(dividend)
        outside = self._outside_dividend(dividend)
        share = self._to_owners(int(dividend.sum()) - outside)
        books.post("profits", share, -dividend, issued=-outside)
        self.dividend = dividend
        share = share + self._research_pay()
        extra = self.bank_surplus()
        if extra > 0:
            bank_share = self._to_owners(extra)
            books.post("bank dividend", bank_share, equity=-extra)
            share = share + bank_share
        self._government(gross, share, has_job)
        income = gross + share
        self.smooth_income = p.income_memory * self.smooth_income + (1 - p.income_memory) * (income - self.taxed + self.benefits)
        self.last_income = (income - self.taxed + self.benefits).astype(float)
        self.reserve = np.where(has_job, np.maximum(self.reserve, gross),
                                np.round(self.reserve * (1 - p.reservation_cut))).astype(np.int64)
        self._failures()

    def bank_surplus(self):
        """The bank pays out everything above its capital target, bond interest included.
        While it turns borrowers away for lack of capital, it keeps its profit instead."""
        p, books = self.p, self.accounts
        if self.refused and p.credit:
            return 0
        return books.equity - self.home_capital() - int(p.bank_capital * int(books.loans.sum()))

    def lending_capital(self):
        """Equity that carries business loans. Stage 5 returns one figure per firm, for its own bank."""
        return max(self.accounts.equity - self.home_capital(), 0)

    # Places where stage 5 adds several banks and innovation. They change nothing before it.
    def _note_refusals(self, refused):
        pass

    def maker_score(self, makers, shop):
        return self.price[makers]

    def _installed(self, shop, maker, amount):
        pass

    def _research_pay(self):
        return 0

    def sales_trend(self):
        """Growth of sales per quarter that shops plan for. None before stage 5."""
        return 0.0

    def _room_to_grow(self):
        """Machines for new work places that a shop wants beyond those in use. None before stage 5."""
        return 0

    # Places where stage 6 lets the player act. They change nothing before it.
    def _owner_orders(self, want):
        return want

    def _owner_payout(self, dividend):
        return dividend

    def _outside_dividend(self, dividend):
        return 0

    def trend_level(self):
        """Productivity level by month, which the central bank takes out of output."""
        return 1.0

    def home_capital(self):
        """Equity the bank holds against home loans. There are none before stage 4."""
        return 0

    def _to_owners(self, pot):
        """Split an amount among households in proportion to deposits."""
        wealth = self.accounts.households
        share = np.floor(pot * (wealth / max(int(wealth.sum()), 1))).astype(np.int64)
        share[int(wealth.argmax())] += pot - int(share.sum())
        return share

    def _government(self, gross, share, has_job):
        """Benefits, and a flat income tax that pays for them and slowly returns debt to zero."""
        p, books = self.p, self.accounts
        level = int(p.benefit * gross[has_job].mean()) if has_job.any() else 0
        self.benefits = np.where(has_job, 0, level)
        interest = int(max(books.debt, 0) * self.policy / 12)
        self.taxed = np.floor(self.tax * (gross + share)).astype(np.int64)
        books.post("benefits", self.benefits, debt=int(self.benefits.sum()))
        books.post("taxes", -self.taxed, debt=-int(self.taxed.sum()))
        books.post("debt interest", equity=interest, debt=interest)
        base = max(int((gross + share).sum()), 1)
        self.benefit_share += (int(self.benefits.sum() + interest) / base - self.benefit_share) / p.tax_memory
        self.tax = float(np.clip(self.benefit_share + p.debt_correction * (books.debt / base - p.debt_months), 0, p.max_tax))

    def _failures(self):
        """A firm worth less than nothing is sold. The bank bears what the sale does not cover."""
        p, books = self.p, self.accounts
        worth = self._worth()
        total = np.maximum(books.loans + np.maximum(worth, 0), 1)
        self.leverage = np.clip(books.loans / total, 0, 1)
        broke = (worth < 0) | (self.unpaid if p.unpaid_fails else False)
        failed = np.flatnonzero(broke)
        self.seen.append((self.leverage.astype(np.float32), broke))
        self.failed, self.failed_firms = failed.size, failed
        self.bailout = 0
        for f in failed:
            cash = np.zeros(p.firms, np.int64)
            taken = min(int(books.firms[f]), int(books.loans[f]))
            cash[f] = -taken
            books.post("failure: cash to bank", 0, cash, loans=cash)
            # New owners buy the machines and add working cash of one month's pay.
            rich = int(books.households.sum())
            price = min(int(p.resale * self.book[f]), rich // 20)
            working = min(int(self.wage[f] * max(self.staff()[f], 1)), rich // 20)
            covered = min(price, int(books.loans[f]))
            lost = int(books.loans[f]) - covered
            gone = np.zeros(p.firms, np.int64)
            gone[f] = -(covered + lost)
            back = np.zeros(p.firms, np.int64)
            back[f] = working + price - covered
            books.post("failure: sale", -self._to_owners(price + working), back, loans=gone, equity=-lost)
            self.book[f] = price
            if p.skill_spread:                       # new owners, new way of working
                self.skill[f] = self.rng.normal(0, p.skill_spread) * self.is_shop[f]
            self.markup[f] = max(self.markup[f], float(self.markup[:self.shops].mean()))
            if p.layoffs:
                crew = np.flatnonzero(self.employer == f)
                self.employer[crew[self.rng.random(crew.size) < p.layoffs]] = -1
            self.rates[f] = self.policy / 12 * p.loan_markup
        self._settle_banks()
        self.net_worth = self._worth()

    def _settle_banks(self):
        p, books = self.p, self.accounts
        floor = int((p.bank_capital * int(books.loans.sum()) + self.home_capital()) / 4)
        if books.equity < floor:
            self.bailout = floor - books.equity
            books.post("bank rescue", equity=self.bailout, debt=self.bailout)

    def _learn_risk(self):
        """Yearly logistic fit of failure on leverage over the last ten years, with a weak first guess."""
        self.seen = self.seen[-120:]
        x = np.concatenate([s[0] for s in self.seen]).astype(float)
        y = np.concatenate([s[1] for s in self.seen]).astype(float)
        a, prior = np.stack([np.ones_like(x), x]), np.array([-8.0, 6.0])
        b, hold = self.odds.copy(), np.diag([0.5, 0.5])
        for _ in range(8):
            q = 1 / (1 + np.exp(-np.clip(b @ a, -30, 30)))
            slope = a @ (y - q) - hold @ (b - prior)
            b = b + np.linalg.solve((a * (q * (1 - q))) @ a.T + hold, slope)
        if np.isfinite(b).all():
            self.odds = np.clip(b, -20, 20)

    def _set_policy(self):
        p = self.p
        if len(self.history) < 13:
            return
        price, output = self.series("price"), self.series("sold") / self.trend_level()
        inflation = self.inflation = price[-1] / price[-13] - 1
        gap = np.log(max(output[-3:].mean(), 1.0) / max(output[-60:].mean(), 1.0))   # safe if trade stops
        if p.fixed_rate is not None:
            return
        goal = p.neutral + inflation + (p.on_inflation - 1) * (inflation - p.target_inflation) + p.on_output * gap
        self.policy = float(np.clip(p.smoothing * self.policy + (1 - p.smoothing) * goal, 0, 1))

    def _change_skill(self):
        """Each shop's productivity drifts by itself. There is no common shock."""
        p = self.p
        if p.skill_spread:
            keep = p.skill_memory ** (1 / 12)
            noise = self.rng.normal(0, p.skill_spread * np.sqrt(1 - keep ** 2), p.firms)
            self.skill = np.where(self.is_shop, keep * self.skill + noise, 0)
            level = np.exp(self.skill - p.skill_spread ** 2 / 2 * self.is_shop)
            self.output = np.maximum(1, np.round(self.base_output * level)).astype(np.int64)

    def step(self):
        self.month += 1
        self._change_skill()
        self.refused = 0
        self._set_wages()
        if self.month == 1:
            self.orders = self.demand[self.shops:].astype(float)
        self.demand[self.shops:] = np.round(self.orders).astype(np.int64)
        self._plan_production()
        self._choose_sellers()
        self._find_jobs()
        plan = self._plan_spending()
        self.demand[:] = 0
        self.sold = self.unmet = made = 0
        self.income = np.zeros(self.p.firms, np.int64)
        opening, machines_before = int(self.stock.sum()), 0
        self._invest()
        staff = self.staff()
        made_daily = np.where(self.is_shop, np.minimum(staff * self.place, self.machines) * self.output // self.place,
                              staff * self.output)
        cash = self.accounts.firms.copy()
        for _ in range(DAYS):
            self._trade_day(plan)
            self.stock += made_daily
            made += int(made_daily.sum())
        self.income += self.accounts.firms - cash
        if int(self.stock.sum()) != opening + made - self.sold or self.stock.min() < 0:
            raise ArithmeticError("goods were created or destroyed")
        self._pay()
        self.accounts.close_month()
        self._record(plan, staff, made_daily)
        if self.month % 3 == 0:
            self._set_policy()
        if self.month % 12 == 0:
            self._learn_risk()

    def _record(self, plan, staff, made_daily):
        s, books = self.shops, self.accounts
        size, shop_staff = staff[:s] - staff[:s].mean(), staff[:s]
        price, cost = self.price[:s], self.unit_cost()[:s]
        busy = staff > 0
        owed = int(books.loans.sum())
        self.history.append((
            1 - staff.sum() / self.p.households, self.vacancy.sum() / self.p.households,
            price.mean() / START_PRICE, price.std() / price.mean(),
            np.average(price / cost, weights=shop_staff) if shop_staff.any() else np.nan,
            self.wage[busy].mean() / START_PRICE if busy.any() else np.nan,
            float(made_daily[:s].sum()) * DAYS / GOOD, (self.sold - self.invested) / GOOD,
            self.unmet / max(int(plan.sum()) * DAYS, 1), self.repriced,
            (size ** 3).mean() / size.std() ** 3 if size.any() else 0.0,
            self.pay_cuts / self.p.firms, self.job_moves,
            self.invested / GOOD, self.failed, owed / START_PRICE,
            float((self.rates * books.loans).sum() / owed * 12) if owed else np.nan, self.policy,
            books.equity / START_PRICE, books.debt / START_PRICE, float(self.leverage[:s].mean()),
            self.refused / START_PRICE, self.tax, (self.machines / self.place).sum(), self.bailout / START_PRICE,
            float(made_daily[s:].sum()) * DAYS / GOOD,
            int(self.seen[-1][1][:s].sum()),
        ))
