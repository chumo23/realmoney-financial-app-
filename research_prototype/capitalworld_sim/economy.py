"""Stage 1 virtual economy: households and firms trading labour and goods.

Base model: Lengnick (2013), doi:10.1016/j.jebo.2012.12.021 (ECO-02 and the rival rules
of ECO-01 and ECO-03). Assenza, Delli Gatti and Grazzini (2015) supply the alternative
price and spending rules. Nothing here is calibrated to a real country.

Money is whole units and goods are whole thousandths of a unit, so accounts are exact.
"""

from dataclasses import dataclass

import numpy as np

DAYS = 21
GOOD = 1000            # goods are counted in thousandths
START_PRICE = 1_000_000


@dataclass(frozen=True)
class EconomyParams:
    households: int = 1000
    firms: int = 100
    # Households, Lengnick (2013) Table 1
    price_search: float = 0.25      # monthly chance of looking for a cheaper seller
    price_gap: float = 0.01         # saving needed to switch
    shortage_search: float = 0.25   # monthly chance of dropping a seller that ran out
    job_visits: int = 5
    on_job_search: float = 0.1
    reservation_cut: float = 0.1
    underpaid_search: float = 1.0   # monthly chance when paid below the wage they expect
    spending_power: float = 0.9
    sellers: int = 7
    # Firms, Lengnick (2013) Table 1
    wage_patience: int = 24         # months fully staffed before cutting pay
    wage_step: float = 0.019
    stock_low: float = 0.25
    stock_high: float = 1.0
    markup_low: float = 1.025
    markup_high: float = 1.15
    price_step: float = 0.02
    price_chance: float = 0.75
    output_per_worker: float = 3.0  # goods per worker per day
    buffer: float = 0.1
    # Alternative rules, Assenza et al. (2015)
    price_rule: str = "lengnick"
    spending_rule: str = "lengnick"
    assenza_price_step: float = 0.1
    income_memory: float = 0.96
    wealth_share: float = 0.05
    income_share: float = 0.4       # Caiani et al. (2016) spending form; the value is hypothetical

    def __post_init__(self):
        if self.price_rule not in ("lengnick", "assenza", "caiani"):
            raise ValueError("unknown price rule")
        if self.spending_rule not in ("lengnick", "assenza", "caiani"):
            raise ValueError("unknown spending rule")
        if not 1 <= self.sellers < self.firms:
            raise ValueError("each household needs fewer sellers than there are firms")
        if self.stock_low >= self.stock_high or self.markup_low >= self.markup_high:
            raise ValueError("lower limits must be below upper limits")


class Accounts:
    """Cash of every household and firm. Each posting takes from one side what it gives the other."""

    def __init__(self, household_cash, firm_cash):
        self.households = household_cash.astype(np.int64)
        self.firms = firm_cash.astype(np.int64)
        self.issued = int(self.households.sum() + self.firms.sum())
        self._open()

    def _open(self):
        self.opening = (self.households.copy(), self.firms.copy())
        self.flows = {}

    def post(self, name, household_change, firm_change, issued=0):
        """Record one kind of payment. Only money issue may change the total."""
        if int(household_change.sum()) + int(firm_change.sum()) != issued:
            raise ValueError(f"{name} does not balance")
        self.households += household_change
        self.firms += firm_change
        self.issued += issued
        old = self.flows.get(name, (0, 0))
        self.flows[name] = (old[0] + household_change, old[1] + firm_change)

    def close_month(self):
        """Check each balance against its own flows, the total, and that nobody is overdrawn."""
        for now, start, side in ((self.households, self.opening[0], 0), (self.firms, self.opening[1], 1)):
            if not np.array_equal(now, start + sum((f[side] for f in self.flows.values()), 0)):
                raise ArithmeticError("a balance does not match its recorded flows")
            if now.min() < 0:
                raise ArithmeticError("an account is overdrawn")
        if int(self.households.sum() + self.firms.sum()) != self.issued:
            raise ArithmeticError("money was created or destroyed")
        self._open()


def _sum_by(index, values, size):
    return np.bincount(index, weights=values, minlength=size).astype(np.int64)


class Economy:
    def __init__(self, params=EconomyParams(), seed=0, productivity=None):
        self.p, self.rng = params, np.random.default_rng(seed)
        H, F, rng = params.households, params.firms, self.rng
        self.shops = F                  # firms that sell to households; stage 2 adds others
        self.output = np.full(F, round(params.output_per_worker * GOOD), dtype=np.int64)
        if productivity is not None:
            self.output = np.round(self.output * productivity).astype(np.int64)
        # Start near the rest point the rules imply; every run then discards a warm-up.
        monthly = DAYS * params.output_per_worker
        self.price = np.round(START_PRICE * rng.uniform(0.98, 1.02, F)).astype(np.int64)
        self.wage = np.full(F, int(monthly * START_PRICE / 1.08), dtype=np.int64)
        self.employer = rng.permutation(np.arange(H) % F)
        self.reserve = self.wage[self.employer].copy()
        cash = np.full(H, int(monthly ** (1 / params.spending_power) * START_PRICE))
        self.accounts = Accounts(cash, np.round(params.buffer * self.wage * self.staff()).astype(np.int64))
        self.demand = self.staff() * self.output * DAYS
        self.stock = self.demand * 6 // 10
        self.sellers = rng.random((H, F)).argsort(axis=1)[:, :params.sellers]
        self.vacancy = np.zeros(F, bool)
        self.staffed_months = rng.integers(0, params.wage_patience, F)
        self.dismiss = np.zeros(F, bool)
        self.short = np.zeros((H, params.sellers), dtype=np.int64)
        self.smooth_income = self.reserve.astype(float)
        self.last_income = self.smooth_income
        self.history = []

    def staff(self):
        return np.bincount(self.employer[self.employer >= 0], minlength=self.p.firms)

    def unit_cost(self):
        return self.wage * GOOD / (DAYS * self.output)

    # --- start of month -------------------------------------------------------------
    def _set_wages(self):
        p, unfilled = self.p, self.vacancy
        self.staffed_months = np.where(unfilled, 0, self.staffed_months + 1)
        step = self.rng.uniform(0, p.wage_step, p.firms)
        change = np.where(unfilled, 1 + step, np.where(self.staffed_months >= p.wage_patience, 1 - step, 1.0))
        self.wage = np.maximum(1, np.round(self.wage * change)).astype(np.int64)

    def _plan_production(self):
        """Hire, fire and reprice. Dismissals decided last month take effect now."""
        p, rng = self.p, self.rng
        for f in np.flatnonzero(self.dismiss):
            workers = np.flatnonzero(self.employer == f)
            if workers.size:
                self.employer[rng.choice(workers)] = -1
        low = self.stock < p.stock_low * self.demand
        high = self.stock > p.stock_high * self.demand
        low |= (self.staff() == 0) & ~high
        cost, old = self.unit_cost(), self.price
        if p.price_rule == "lengnick":
            hire, fire = low, high
            step = rng.uniform(0, p.price_step, p.firms)
            act = rng.random(p.firms) < p.price_chance
            up = low & act & (old < p.markup_high * cost)
            down = high & act & (old > p.markup_low * cost)
            new = old * np.where(up, 1 + step, np.where(down, 1 - step, 1.0))
        elif p.price_rule == "caiani":
            hire, fire = low, high
            new = self._markup_prices()
        else:
            # Price or quantity, never both; a price never goes below unit cost.
            step = rng.uniform(0, p.assenza_price_step, p.firms)
            cheap = old < old.mean()
            up, down = low & cheap, high & ~cheap
            hire, fire = low & ~cheap, high & cheap
            new = old * np.where(up, 1 + step, np.where(down, 1 - step, 1.0))
            new = np.where(down, np.maximum(new, np.minimum(cost, old)), new)
        self.price = np.maximum(1, np.round(new)).astype(np.int64)
        self.repriced = float((self.price != old).mean())
        self.vacancy, self.dismiss = hire.copy(), fire.copy()

    def _choose_sellers(self):
        p, rng, H = self.p, self.rng, self.p.households
        weight = np.cumsum(self.staff()[:self.shops] + 0.0)
        look = np.flatnonzero(rng.random(H) < p.price_search)
        slot = rng.integers(0, p.sellers, look.size)
        found = np.searchsorted(weight, rng.random(look.size) * weight[-1], side="right") if weight[-1] else None
        if found is not None:
            new = (self.sellers[look] == found[:, None]).any(axis=1)
            better = self.price[found] <= (1 - p.price_gap) * self.price[self.sellers[look, slot]]
            take = ~new & better
            self.sellers[look[take], slot[take]] = found[take]
            self.short[look[take], slot[take]] = 0
        total = self.short.sum(axis=1)
        drop = np.flatnonzero((total > 0) & (rng.random(H) < p.shortage_search))
        if drop.size:
            reach = np.cumsum(self.short[drop], axis=1)
            slot = (reach <= (rng.random(drop.size) * total[drop])[:, None]).sum(axis=1)
            found = rng.integers(0, self.shops, drop.size)
            fresh = ~(self.sellers[drop] == found[:, None]).any(axis=1)
            self.sellers[drop[fresh], slot[fresh]] = found[fresh]
        self.short[:] = 0

    def _find_jobs(self):
        p, rng = self.p, self.rng
        has_job = self.employer >= 0
        pay = np.where(has_job, self.wage[self.employer], 0)
        unhappy = has_job & (pay < self.reserve)
        chance = np.where(unhappy, p.underpaid_search, p.on_job_search)
        looking = ~has_job | (rng.random(p.households) < chance)
        self.job_moves = 0
        people = rng.permutation(np.flatnonzero(looking))
        visits = rng.integers(0, p.firms, (people.size, p.job_visits))
        for h, firms in zip(people, visits):
            if self.employer[h] < 0:
                for f in firms:
                    if self.vacancy[f] and self.wage[f] >= self.reserve[h]:
                        self.employer[h], self.vacancy[f] = f, False
                        break
            elif self.vacancy[firms[0]] and self.wage[firms[0]] > pay[h]:
                self.employer[h], self.vacancy[firms[0]] = firms[0], False
                self.job_moves += 1

    def _plan_spending(self):
        p, cash = self.p, self.accounts.households
        level = self.price[self.sellers].mean(axis=1)
        real = cash / level
        if p.spending_rule == "lengnick":
            want = np.minimum(real ** p.spending_power, real)
        elif p.spending_rule == "caiani":
            want = np.minimum((p.income_share * self.last_income + p.wealth_share * cash) / level, real)
        else:
            want = np.minimum((self.smooth_income + p.wealth_share * cash) / level, real)
        return np.floor(want * GOOD / DAYS).astype(np.int64)

    # --- each day -------------------------------------------------------------------
    def _seller_weights(self):
        """How likely each household is to go to each seller it knows. None means all are equally likely."""
        return None

    def _trade_day(self, plan):
        p, rng = self.p, self.rng
        left, cash = plan.copy(), self.accounts.households.copy()
        spent, earned = np.zeros(p.households, np.int64), np.zeros(p.firms, np.int64)
        tried = np.zeros((p.households, p.sellers), bool)
        active = rng.permutation(np.flatnonzero(left > 0))
        weight = self._seller_weights()
        for visit in range(p.sellers):
            if weight is not None:
                # The largest log(u)/weight picks each seller with a chance in proportion to its weight.
                draw = np.log(rng.random((active.size, p.sellers))) / weight[active]
                slot = np.where(tried[active], -np.inf, draw).argmax(axis=1)
            elif visit == 0:
                slot = rng.integers(0, p.sellers, active.size)
            else:
                slot = np.where(tried[active], -1.0, rng.random((active.size, p.sellers))).argmax(axis=1)
            tried[active, slot] = True
            firm = self.sellers[active, slot]
            ask = np.minimum(left[active], cash[active] * GOOD // self.price[firm])
            # First come, first served at each firm, in the day's random order.
            order = firm.argsort(kind="stable")
            f, a = firm[order], ask[order]
            before = np.cumsum(a) - a
            first = np.r_[True, f[1:] != f[:-1]]
            before -= np.maximum.accumulate(np.where(first, before, 0))
            got = np.empty_like(ask)
            got[order] = np.clip(self.stock[f] - before, 0, a)
            cost = got * self.price[firm] // GOOD
            left[active] -= got
            cash[active] -= cost
            spent[active] += cost
            earned += _sum_by(firm, cost, p.firms)
            self.stock -= _sum_by(firm, got, p.firms)
            self.demand += _sum_by(firm, ask, p.firms)
            self.short[active, slot] += ask - got
            self.sold += int(got.sum())
            # Stop at 95% served, or when the household is out of money.
            keep = (left[active] > 0.05 * plan[active]) & (got < ask)
            active = active[keep]
            if active.size == 0:
                break
        self.accounts.post("goods", -spent, earned)
        self.unmet += int(left[left > 0.05 * plan].sum())

    # --- end of month ---------------------------------------------------------------
    def _pay(self):
        p, books = self.p, self.accounts
        staff = self.staff()
        affordable = books.firms // np.maximum(staff, 1)
        self.pay_cuts = int(((affordable < self.wage) & (staff > 0)).sum())
        # A firm short of cash pays less this month; its posted wage stays (our reading of the paper).
        paid = np.minimum(self.wage, affordable)
        has_job = self.employer >= 0
        income = np.where(has_job, paid[self.employer], 0)
        books.post("wages", income, -paid * staff)
        profit = np.maximum(0, books.firms - np.ceil(p.buffer * self.wage * staff).astype(np.int64))
        self.profit = profit
        pot, wealth = int(profit.sum()), books.households
        share = np.floor(pot * (wealth / max(int(wealth.sum()), 1))).astype(np.int64)
        gap = pot - int(share.sum())            # rounding, a few units
        share[int(wealth.argmax())] += gap
        books.post("profits", share, -profit)
        self.smooth_income = p.income_memory * self.smooth_income + (1 - p.income_memory) * (income + share)
        self.last_income = (income + share).astype(float)
        self.reserve = np.where(has_job, np.maximum(self.reserve, income),
                                np.round(self.reserve * (1 - p.reservation_cut))).astype(np.int64)

    def add_money(self, amounts):
        """Test shock: newly issued money given to households."""
        self.accounts.post("issue", amounts.astype(np.int64), np.zeros(self.p.firms, np.int64), int(amounts.sum()))

    def step(self):
        self._set_wages()
        self._plan_production()
        self._choose_sellers()
        self._find_jobs()
        plan = self._plan_spending()
        self.demand = np.zeros(self.p.firms, np.int64)
        self.sold = self.unmet = made = 0
        opening = int(self.stock.sum())
        staff = self.staff()
        for _ in range(DAYS):
            self._trade_day(plan)
            self.stock += staff * self.output
            made += int((staff * self.output).sum())
        if int(self.stock.sum()) != opening + made - self.sold or self.stock.min() < 0:
            raise ArithmeticError("goods were created or destroyed")
        self._pay()
        self.accounts.close_month()
        size = staff - staff.mean()
        busy = staff > 0
        self.history.append((
            1 - staff.sum() / self.p.households,
            self.vacancy.sum() / self.p.households,
            self.price.mean() / START_PRICE,
            self.price.std() / self.price.mean(),
            np.average(self.price / self.unit_cost(), weights=staff) if busy.any() else np.nan,
            self.wage[busy].mean() / START_PRICE if busy.any() else np.nan,
            made / GOOD, self.sold / GOOD,
            self.unmet / max(int(plan.sum()) * DAYS, 1),
            self.repriced,
            (size ** 3).mean() / size.std() ** 3 if size.any() else 0.0,
            self.pay_cuts / self.p.firms,
            self.job_moves,
        ))

    COLUMNS = ("unemployment", "vacancies", "price", "price_spread", "markup", "wage", "output",
               "sold", "unmet", "repriced", "size_skew", "pay_cuts", "job_moves")

    def run(self, months):
        for _ in range(months):
            self.step()
        return self

    def series(self, name):
        return np.array([row[self.COLUMNS.index(name)] for row in self.history])
