"""Stage 5b virtual economy: growth from research by machine makers.

Research, imitation, the choice between machines and wages that follow productivity are taken from
Dosi, Fagiolo and Roventini (2010), doi:10.1016/j.jedc.2010.06.018. The rest is marked ADAPTED.
Nothing here is calibrated to a real country.
"""

from dataclasses import dataclass

import numpy as np

from .banking import BankingEconomy, BankingParams, split
from .economy import DAYS, GOOD


@dataclass(frozen=True)
class GrowthParams(BankingParams):
    innovation: bool = True
    research_open: int = 240          # month
    research: float = 0.04            # share of a maker's sales
    to_new: float = 0.5               # share of research aimed at something new; the rest at copying
    find_chance: float = 0.1         # UNCALIBRATED: success per month of one researcher; sets the pace of growth
    step_range: float = 0.15          # a new idea changes productivity by -15% to +15%
    step_shape: float = 3.0           # both shapes of the Beta distribution
    payback: float = 9.0              # months of labour cost that buyers weigh against the price, 3 quarters
    makers_catch_up: bool = True
    plan_for_growth: bool = True
    support: float = 0.0              # monthly payment to every household in a deep slump at zero rates, in average pay
    support_from: float = 0.1         # unemployment above which it is paid
    wages_follow: float = 1.0         # share of productivity growth passed into all wages, Dosi et al. (2010)
    plan_one_more: bool = True        # sold-out shops without a free work place buy machines for one more worker


class GrowingEconomy(BankingEconomy):
    COLUMNS = BankingEconomy.COLUMNS + ("productivity", "best_machine", "new_ideas", "copies", "research_staff")

    def __init__(self, params=GrowthParams(), seed=0, productivity=None):
        super().__init__(params, seed, productivity)
        self.ideas = np.random.default_rng([seed, 5])
        self.growing = False
        self.tech_levels = []
        self.found = self.copied = 0
        self.researchers = 0.0

    def open_research(self):
        k = self.p.makers
        self.saves_use = np.ones(k)       # A: output per worker of those who use the maker's machines
        self.saves_make = np.ones(k)      # B: output per worker in making them
        self.tech = np.ones(self.p.firms)
        self.start_output, self.start_place = self.base_output.copy(), self.place
        self.place = np.full(self.p.firms, self.place, np.int64)
        self.growing = True

    def tech_level(self):
        """Average productivity from technology, weighted by staff."""
        return float(np.average(self.tech, weights=self.staff() + 0.01)) if self.growing else 1.0

    def _apply(self):
        self.tech[self.shops:] = self.saves_make
        self.base_output = np.maximum(np.round(self.start_output * self.tech), 1).astype(np.int64)
        self.output = self.base_output.copy()
        # A better machine makes more with the same worker, so a work place holds more of it. Output per machine stays.
        self.place = np.round(self.start_place * np.where(self.is_shop, self.tech, 1)).astype(np.int64)

    # --- buyers ---------------------------------------------------------------------
    def _value_for_money(self, price, use, wage):
        """Cost of a machine per unit of monthly output plus the labour cost over the payback time."""
        p = self.p
        return p.machine_months * price + p.payback * wage * GOOD / (DAYS * p.output_per_worker * GOOD * use)

    def maker_score(self, makers, shop):
        if not self.growing:
            return super().maker_score(makers, shop)
        return self._value_for_money(self.price[makers], self.saves_use[makers - self.shops], self.wage[shop])

    def _installed(self, shop, maker, amount):
        if self.growing and amount:
            have = int(self.machines[shop])
            self.tech[shop] = (self.tech[shop] * have + self.saves_use[maker - self.shops] * amount) / (have + amount)

    # --- research -------------------------------------------------------------------
    def _research_pay(self):
        """Makers pay researchers a share of their sales. Success depends on how many they can pay."""
        if not self.growing:
            return 0
        p, rng, books, s = self.p, self.ideas, self.accounts, self.shops
        spent = np.zeros(p.firms, np.int64)
        spent[s:] = np.minimum(np.maximum(p.research * self.income[s:], 0).astype(np.int64), books.firms[s:])
        total = int(spent.sum())
        if not total:
            return 0
        pay = split(total, np.ones(p.households))
        books.post("research", pay, -spent)
        usual = float(np.average(self.wage, weights=self.staff() + 1e-9))      # researchers earn the average wage
        staff = spent[s:] / usual
        self.researchers = float(staff.sum())
        lucky = lambda part: rng.random(p.makers) < 1 - np.exp(-p.find_chance * part * staff)
        new, copy = lucky(p.to_new), lucky(1 - p.to_new)
        draw = p.step_range * (2 * rng.beta(p.step_shape, p.step_shape, (2, p.makers)) - 1)
        use, make = self.saves_use.copy(), self.saves_make.copy()
        labour = DAYS * p.output_per_worker
        cost = lambda a, b, k: self._value_for_money((1 + self.markup[s + k]) * usual / (labour * b), a, usual)
        for k in range(p.makers):
            options = [(use[k], make[k], 0)]
            if new[k]:
                options.append((use[k] * (1 + draw[0, k]), make[k] * (1 + draw[1, k]), 1))
            if copy[k]:
                far = np.hypot(np.log(use / use[k]), np.log(make / make[k]))
                near = np.where(np.arange(p.makers) == k, 0, 1 / (far + 0.01))
                j = rng.choice(p.makers, p=near / near.sum())
                options.append((use[j], make[j], 2))
            a, b, how = min(options, key=lambda o: cost(o[0], o[1], k))
            self.saves_use[k], self.saves_make[k] = a, b
            self.found += how == 1
            self.copied += how == 2
        return pay

    def _room_to_grow(self):
        """ADAPTED from the expansion rule of Dosi et al. (2010), where firms buy machines when planned output exceeds
        what they can make. Without it a shop with fewer than six workers could never grow, because its machines were
        never fully used. Sold-out shops then kept high prices, and profits outgrew pay for a century."""
        if not (self.growing and self.p.plan_one_more):
            return 0
        return np.where(self.blocked, self.place, 0)

    def _government(self, gross, share, has_job):
        """ADAPTED: once the policy rate can go no lower and unemployment is high, the state pays every household
        a small amount, financed by debt. Miyamoto, Nguyen and Sergeyev (2018) find that public spending lifts output
        about twice as much at the zero bound. Its size and the 10% threshold are UNCALIBRATED."""
        super()._government(gross, share, has_job)
        p = self.p
        self.support_paid = 0
        if self.growing and p.support and self.policy < 0.0025 and 1 - has_job.mean() > p.support_from and has_job.any():
            aid = np.full(p.households, int(p.support * gross[has_job].mean()), np.int64)
            self.support_paid = int(aid.sum())
            self.accounts.post("slump support", aid, debt=self.support_paid)
            self.benefits = self.benefits + aid

    # --- effects elsewhere ----------------------------------------------------------
    def _set_wages(self):
        p, s = self.p, self.shops
        if self.growing and p.makers_catch_up:
            # ADAPTED: a maker with more orders than it can fill, and pay below average, is short of workers even if its
            # one vacancy was filled. It raises pay as after an unfilled vacancy. Otherwise its pay fell to a third
            # of the average in long runs, and shops ran out of machines.
            staff = self.staff()
            short = (self.orders > staff[s:] * self.output[s:] * DAYS) & (self.wage[s:] < np.average(self.wage, weights=staff + 1e-9))
            self.vacancy[s:] |= short
        super()._set_wages()
        if self.growing and len(self.tech_levels) > 13:
            # All wages follow average productivity of the last year, a little each month.
            smooth = np.log(np.mean(self.tech_levels[-12:]) / np.mean(self.tech_levels[-13:-1]))
            rise = np.exp(p.wages_follow * smooth)
            self.wage = np.maximum(np.round(self.wage * rise), 1).astype(np.int64)
            self.reserve = np.round(self.reserve * rise).astype(np.int64)

    def trend_level(self):
        return np.array(self.tech_levels[-len(self.history):])

    def growth_outlook(self):
        """Investors expect the growth of the last ten years to go on."""
        n = min(len(self.tech_levels) - 1, 120)
        if not self.growing or n < 24:
            return 0.0
        return float(np.clip(12 / n * np.log(self.tech_levels[-1] / self.tech_levels[-1 - n]), 0, 0.04))

    def sales_trend(self):
        """ADAPTED: shops plan machines for the same growth. Without it capacity lags and markups keep rising."""
        return self.growth_outlook() / 4 if self.p.plan_for_growth else 0.0

    def step(self):
        self.found = self.copied = 0
        if self.growing:
            self._apply()
        elif self.p.innovation and self.month + 1 >= self.p.research_open:
            self.open_research()
        self.tech_levels.append(self.tech_level())
        super().step()
        self.history[-1] = self.history[-1] + (
            self.tech_levels[-1], float((self.saves_use * self.saves_make).max() ** 0.5) if self.growing else 1.0,
            self.found, self.copied, self.researchers)
