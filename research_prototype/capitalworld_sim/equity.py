"""Stage 3 virtual economy: a share market built on the shops' own accounts.

Price movements follow the DCA-HPM model of Franke and Westerhoff (2012),
doi:10.1016/j.jedc.2011.10.004: investors switch between valuing a company and following the
trend, and a dealer moves the price with net orders. Shocks shared by all shares follow the idea
of Schmitt and Westerhoff (2014), doi:10.1016/j.jedc.2014.05.009. Company value is a present
value of profits that drift back towards the average, after Ohlson (1995),
doi:10.1111/j.1911-3846.1995.tb00461.x. The rest is marked ADAPTED.
Nothing here is calibrated to a real country.
"""

from dataclasses import dataclass

import numpy as np

from .credit import CreditEconomy, CreditParams
from .economy import DAYS

QUARTER = 3 * DAYS


@dataclass(frozen=True)
class EquityParams(CreditParams):
    # Investors, Franke and Westerhoff (2012), DCA-HPM estimates for the S&P 500, 1980 to 2007
    value_pull: float = 0.12          # phi
    trend_pull: float = 1.5           # chi
    mood_bias: float = -0.327         # alpha 0
    herding: float = 1.79             # alpha n
    mispricing_pull: float = 18.43    # alpha p
    value_noise: float = 0.758        # sigma f
    trend_noise: float = 2.087        # sigma c
    impact: float = 0.01              # mu
    switching: bool = True
    open_month: int = 240             # after the real side has settled
    own_noise: float = 0.35           # ADAPTED: order shocks in one share, relative to shocks shared by all
    # Company value
    premium: float = 0.0432           # Fama and French (2002), earnings-growth estimate
    persistence: float = 0.6          # first guess; investors then learn it from company reports
    rate_memory: float = 60.0         # ADAPTED: months over which investors average the real rate
    news_at_once: float = 1.0         # ADAPTED: share of a value change the dealer quotes at once
    value_floor: float = 0.1          # ADAPTED: least value, as a share of the average company
    profit_floor: float = 0.25        # ADAPTED: least average profit used for scaling, as a share of the ten-year average
    learn_companies: bool = False     # ADAPTED, stage 6: investors learn from each company's own record how long profits last and who fails
    # Dealer. Order size: buying 1% of the shares moves the price 5%, Gabaix and Koijen (2021)
    price_multiple: float = 5.0
    shares: int = 1_000_000           # per company
    dealer_shares: float = 0.2        # ADAPTED: aimed at, as a share of each company
    dealer_cash: float = 0.2          # ADAPTED: at the start, as a share of all company value
    investor_cash: float = 0.2        # ADAPTED: the same
    dealer_strain: float = 0.5        # ADAPTED: how much prices move more when the dealer has lost capital
    # Household spending from changes in share wealth, per year,
    # Chodorow-Reich, Nenov and Simsek (2021). 0 switches the link off.
    wealth_link: float = 0.032
    wealth_habit: float = 0.71        # share of the old reaction left after a quarter, Carroll et al. (2011)
    lasting_share: float = 0.23       # ADAPTED: part of a gap between price and value that owners treat as lasting


class ShareBooks:
    """Shares and cash of investors and the dealer. Trading only moves them between the two."""

    def __init__(self, shares, investor_shares, investor_cash, dealer_cash):
        self.total = np.asarray(shares, np.int64)
        self.investor = np.asarray(investor_shares, np.int64)
        self.dealer = self.total - self.investor
        self.player = np.zeros_like(self.total)     # stage 6
        self.cash = [int(investor_cash), int(dealer_cash)]
        self.money = sum(self.cash)

    def trade(self, wanted, price):
        """Investors buy (positive) or sell, as far as shares and cash allow. Returns shares traded."""
        done = np.clip(wanted, -self.investor, self.dealer).astype(np.int64)
        cost = np.rint(done * price).astype(np.int64)
        for side, sign in ((0, 1), (1, -1)):       # buyers may not overdraw: 0 investors, 1 dealer
            need = int((sign * cost).clip(0).sum())
            if need > self.cash[side]:
                part = self.cash[side] / need
                buying = sign * done > 0
                done = np.where(buying, np.trunc(done * part), done).astype(np.int64)
                cost = np.where(buying, np.trunc(done * price), cost).astype(np.int64)
        self.investor += done
        self.dealer -= done
        self.cash[0] -= int(cost.sum())
        self.cash[1] += int(cost.sum())
        return done

    def relist(self, firms):
        """A failed company's shares become worthless and its new owners receive new ones."""
        self.investor[firms] = self.total[firms]
        self.dealer[firms] = self.player[firms] = 0

    def pay_investors(self, amount):
        amount = int(np.clip(amount, -self.cash[0], self.cash[1]))
        self.cash[0] += amount
        self.cash[1] -= amount

    def check(self):
        if (sum(self.cash) != self.money or min(self.cash) < 0 or self.investor.min() < 0
                or min(self.dealer.min(), self.player.min()) < 0
                or not np.array_equal(self.investor + self.dealer + self.player, self.total)):
            raise ArithmeticError("the share books do not balance")


class ShareEconomy(CreditEconomy):
    COLUMNS = CreditEconomy.COLUMNS + ("index", "index_value", "index_mispricing", "trend_share", "dealer_capital",
                                       "unfilled", "earnings", "persistence", "real_rate", "share_wealth", "dividends")

    def __init__(self, params=EquityParams(), seed=0, productivity=None):
        super().__init__(params, seed, productivity)
        self.seen_month, self.estimates, self.trust, self.settled_view = -1, [], 0.5, 0.0
        self.fails_soon, self.broke_before, self.record = None, [], []
        # A separate random stream, so the share market cannot disturb the draws of the real side.
        self.luck = np.random.default_rng([seed, 3])
        self.open = False
        self.daily, self.monthly, self.reports = [], [], []
        self.worth_before = self._worth()[:self.shops]
        self.persistence = params.persistence
        self.weights = np.full(4, params.persistence / 4)
        self.real_rate = params.neutral

    # --- company value --------------------------------------------------------------
    def _earnings(self):
        """This month's profit: change in net worth plus dividends, without new owners' money."""
        worth = self._worth()[:self.shops]
        gain = worth - self.worth_before + self.dividend[:self.shops]
        new = self.failed_firms[self.failed_firms < self.shops]
        gain[new] = self.profit[new]
        self.worth_before = worth
        return gain

    def _learn_forecast(self):
        """Yearly least-squares fit, from ten years of reports, of how profit moves relative to the average.

        `weights` turn the last four quarters into a forecast of the next year. `persistence` is the
        share of a forecast gap that is left one year further on.
        """
        months = np.array(self.reports)
        if len(months) < 60 or months.sum() <= 0:
            return
        total = np.vstack([np.zeros(self.shops), months.cumsum(axis=0)])
        least = self.p.profit_floor * months.mean()

        def span(start, stop):
            made = total[stop] - total[start]
            scale = np.maximum(made.mean(axis=1), least * (stop - start))[:, None]
            return (made - made.mean(axis=1)[:, None]) / scale

        t = np.arange(12, len(months) - 23, 3)
        quarters = np.stack([span(t - 3 * k - 3, t - 3 * k).ravel() for k in range(4)])
        ahead, later = span(t, t + 12).ravel(), span(t + 12, t + 24).ravel()
        w = np.linalg.solve(quarters @ quarters.T + 1e-6 * np.eye(4), quarters @ ahead)
        guess = w @ quarters
        self.weights = np.clip(w, -1, 1)
        self.persistence = float(np.clip(guess @ later / max(guess @ ahead, 1e-9), 0, 0.95))

    def _long_record(self, total, falls, t):
        """Yearly profit against the average company, over up to five years without a failure, up to months t."""
        long, count = total[t] - total[t - 12], np.full((t.size, total.shape[1]), 12)
        for months in range(24, 61, 12):
            whole = falls[t] == falls[t - months]
            long, count = np.where(whole, total[t] - total[t - months], long), np.where(whole, months, count)
        return self._against_average(long / count * 12)

    def _latest(self, total, falls, t):
        """Yearly pace of profit against the average company: last month, quarter and year, and the long record."""
        pace = [self._against_average(12 / n * (total[t] - total[t - n])) for n in (1, 3, 12)]
        return np.stack(pace + [self._long_record(total, falls, t)])

    @staticmethod
    def _terms(latest):
        """A loss counts as no profit here, because losses seldom last: the company recovers or fails."""
        return np.vstack([np.maximum(latest, -1), np.ones(latest.shape[1])])

    def _against_average(self, year):
        return np.clip(year / np.maximum(year.mean(axis=1), 12 * self.least)[:, None] - 1, -2, 20)

    def _learn_companies(self):
        """What 15 years of reports say about how much of a profit gap lasts, and about failure. Stage 6.

        `next_year` and `lasting` say how much of a company's profit gaps is left within a year and four to five years on. Fama and French (2000) find that such gaps fade, but only in part. Errors count less for larger
        companies, or a few of them would set the rule. Companies that failed on the way are left out, because the
        chance of failure within a year is learned on its own, from the last month and quarter."""
        months, broke = np.array(self.record), np.array(self.broke_before)
        if len(months) < 168 or months.sum() <= 0:
            return
        total = np.vstack([np.zeros(self.shops), months.cumsum(axis=0)])
        falls = np.vstack([np.zeros(self.shops), broke.cumsum(axis=0)])
        self.least = self.p.profit_floor * months.mean()
        for year, name in ((1, "next_year"), (5, "lasting")):
            t = np.arange(60, len(months) + 1 - 12 * year)
            now, later = self._latest(total, falls, t), self._against_average(total[t + 12 * year] - total[t + 12 * year - 12])
            kept = falls[t + 12 * year] == falls[t]
            x, each = self._terms(now[:, kept]), 1 / (np.maximum(1 + now[3][kept], 0) + self.p.profit_floor)
            setattr(self, name, np.linalg.solve((x * each) @ x.T + 0.01 * each.sum() * np.diag([1, 1, 1, 1, 0]), (x * each) @ later[kept]))
        self.fails_soon = self._learn_failures(total, falls, np.arange(60, len(months) - 11), 0, 12)
        self.fails_later = self._learn_failures(total, falls, np.arange(60, len(months) - 59), 36, 60)

    def _learn_failures(self, total, falls, t, start, stop):
        """Logistic regression of failure between two later dates on the last month and quarter."""
        there = falls[t + start] == falls[t]
        x = np.minimum(self._latest(total, falls, t)[:2, there], 3)
        x, y = np.vstack([x, np.ones(x.shape[1])]), (falls[t + stop] > falls[t + start])[there].astype(float)
        w, hold = np.array([0, 0, np.log((y.mean() + 1e-3) / (1 - y.mean()))]), np.array([1, 1, 0.01])
        for _ in range(12):
            q = 1 / (1 + np.exp(-(w @ x)))
            h = (x * q * (1 - q)) @ x.T + np.diag(hold)
            w = w + np.clip(np.linalg.solve(h, x @ (y - q) - hold * w * np.array([1, 1, 0])), -1, 1)
        return w

    def _value_from_record(self, mean):
        """Lasting profit for good, the rest of next year's forecast fading, both weighed by the chance of failure."""
        p = self.p
        total = np.vstack([np.zeros(self.shops), np.cumsum(self.record[-60:], axis=0)])
        falls = np.vstack([np.zeros(self.shops), np.cumsum(self.broke_before[-60:], axis=0)])
        end = np.array([len(total) - 1])
        latest = self._latest(total, falls, end)[:, 0]
        ahead, last = np.maximum(self.next_year @ self._terms(latest), -1), np.maximum(self.lasting @ self._terms(latest), -1)
        x = np.vstack([np.minimum(latest[:2], 3), np.ones(self.shops)])
        now, usual = 1 / (1 + np.exp(-(self.fails_soon @ x))), 0.5 / (1 + np.exp(-(self.fails_later @ x)))      # both per year
        rate = max(self.real_rate - self.growth_outlook(), 0) + p.premium
        value = (1 + last) / (rate + usual) + (ahead - last) / (1 + rate + usual - self.persistence)
        return self._second_look(mean * np.maximum(value * (1 - np.maximum(now - usual, 0)), p.value_floor / rate))

    def _second_look(self, value):
        """ADAPTED: one month's accounts are noisy, so investors move only part of the way to each new estimate of what a
        company is worth next to the others. `trust` is the part that would have come closest to the estimates made
        a year later. The level of the whole market follows at once."""
        if self.seen_month == self.month:
            return self.calm
        self.seen_month, level = self.month, np.log(value).mean()
        new = np.log(value) - level
        self.estimates = (self.estimates + [new])[-180:]
        broke = self.broke_before[-1]
        if len(self.estimates) == 1:
            self.settled_view = new
        self.settled_view = np.where(broke, new, self.settled_view + self.trust * (new - self.settled_view))
        self.calm = np.exp(level + self.settled_view)
        if len(self.estimates) >= 48 and self.month % 12 == 0:
            seen, broke = np.array(self.estimates), np.array(self.broke_before[-len(self.estimates):])
            falls, misses, tries = broke.cumsum(axis=0), [], np.linspace(0.05, 1, 20)
            for part in tries:
                view, error = seen[0], 0.0
                for t in range(1, len(seen) - 12):
                    view = np.where(broke[t], seen[t], view + part * (seen[t] - view))
                    if t >= 12:
                        error += float(((seen[t + 12] - view) ** 2)[falls[t + 12] == falls[t]].sum())
                misses.append(error)
            self.trust = float(tries[int(np.argmin(misses))])
        return self.calm

    def company_value(self):
        """Present value of profit that drifts back to the average, at the real rate plus premium and failure risk."""
        p, months = self.p, np.array(self.reports[-12:])
        least = max(p.profit_floor * float(np.mean(self.reports)), 1.0)      # a month, when most companies lose money
        mean = 12 * max(float(months.mean()), least)
        quarters = months[::-1].reshape(4, 3, -1).sum(axis=1)
        usual = quarters.mean(axis=1)
        gaps = (quarters - usual[:, None]) / np.maximum(usual, 3 * least)[:, None]
        if self.fails_soon is not None:
            return self._value_from_record(mean)
        ahead = mean * np.clip(self.weights @ gaps, -1, None)
        risk = 12 * self.failure_odds(self.leverage[:self.shops])
        rate = np.maximum(self.real_rate - self.growth_outlook(), 0) + p.premium + np.minimum(risk, 1)
        value = mean / rate + ahead / (1 + rate - self.persistence)
        return np.maximum(value, p.value_floor * mean / (max(self.real_rate - self.growth_outlook(), 0) + p.premium))

    def growth_outlook(self):
        """Real growth of profits that investors expect in the long run. None before stage 5."""
        return 0.0

    # --- the market -----------------------------------------------------------------
    def open_market(self):
        p, s = self.p, self.shops
        self.value = self.company_value()
        self.log_value = np.log(self.value / p.shares)
        self.gap = np.zeros(s)                       # log price minus log value
        self.last_move = np.zeros(s)
        self.valuers = 0.5                           # share of investors who trade on value
        shares = np.full(s, p.shares)
        whole = float(self.value.sum())
        self.books = ShareBooks(shares, np.rint(shares * (1 - p.dealer_shares)), p.investor_cash * whole, p.dealer_cash * whole)
        # These deposits are an opening endowment held apart from the real side.
        self.index, self.index_value, self.day = 1.0, 1.0, 0
        self.extra_wealth = 0.0
        self.open = True

    def share_price(self):
        return np.exp(self.log_value + self.gap)

    def dealer_capital(self):
        """The dealer's cash and shares, relative to its aim."""
        aim = (self.p.dealer_shares + self.p.dealer_cash) * float(self.value.sum())
        return (self.books.cash[1] + float(self.books.dealer @ self.share_price())) / aim

    def _share_day(self, target):
        p, s, rng = self.p, self.shops, self.luck
        old = self.share_price()
        due = np.flatnonzero(np.arange(s) % QUARTER == self.day % QUARTER)
        before = self.log_value[due]
        self.log_value[due], self.value[due] = target[due], np.exp(target[due]) * p.shares
        self.gap[due] += (1 - p.news_at_once) * (before - self.log_value[due])
        both, own = rng.normal(size=2), rng.normal(size=(2, s))
        shock = both[:, None] + p.own_noise * own
        by_value = -p.value_pull * self.gap + p.value_noise * shock[0]
        by_trend = p.trend_pull * self.last_move + p.trend_noise * shock[1]
        n = self.valuers
        order = n * by_value + (1 - n) * by_trend
        strain = np.clip(self.capital, 0.25, 4.0) ** -p.dealer_strain
        market_gap = float(self.gap.mean())
        self.gap = self.gap + p.impact * strain * order
        price = self.share_price()
        wanted = np.rint(order * p.impact / p.price_multiple * p.shares)
        done = self.books.trade(wanted, price)
        self.unfilled += float(np.abs(wanted - done).sum()), float(np.abs(wanted).sum())
        if p.switching:
            pull = p.herding * (2 * n - 1) + p.mood_bias + p.mispricing_pull * market_gap ** 2
            self.valuers = float(1 / (1 + np.exp(-pull)))
        self.last_move = np.log(price / old)
        weight = old / old.sum()
        gain = float(weight @ (price / old)) - 1
        self.index *= 1 + gain
        self.daily.append((gain, self.valuers, np.log(price / old).astype(np.float32)))
        self.day += 1

    def _share_month(self):
        p, s = self.p, self.shops
        real = self.policy - self.inflation
        self.real_rate += (real - self.real_rate) / p.rate_memory
        self.reports = (self.reports + [self._earnings()])[-120:]
        self.broke_before = (self.broke_before + [np.isin(np.arange(s), self.failed_firms)])[-180:]
        self.record = (self.record + [self.reports[-1]])[-180:]
        if self.month % 12 == 0:
            self._learn_forecast()
            if p.learn_companies:
                self._learn_companies()
        if self.month < p.open_month:
            return
        if not self.open:
            self.open_market()
        # Dividends of this month and failures, before trading resumes.
        price = self.share_price()
        cap = float(price.sum() * p.shares)
        paid = float(self.dividend[:s].sum())
        broke = self.failed_firms[self.failed_firms < s]
        lost = float(price[broke].sum() * p.shares)
        self.index *= 1 + (paid - lost) / cap
        extra = self.dividend[:s] / (price * p.shares)
        extra[broke] = -1                                  # holders of a failed company lose everything
        target = np.log(self.company_value() / p.shares)
        if broke.size:
            self.books.relist(broke)
            self.log_value[broke], self.gap[broke], self.last_move[broke] = target[broke], self.gap.mean(), 0
            self.value[broke] = np.exp(target[broke]) * p.shares
        self.monthly.append((extra.astype(np.float32), self.share_price(), np.exp(self.gap)))
        self.unfilled = np.zeros(2)
        for _ in range(DAYS):
            self.capital = self.dealer_capital()
            self._share_day(target)
        # The dealer pays out what it holds above its aim.
        spare = (self.capital - 1) * (p.dealer_shares + p.dealer_cash) * float(self.value.sum())
        if spare > 0:
            self.books.pay_investors(min(spare, self.books.cash[1] / 2))
        self.books.check()
        self.wealth = float(self.share_price().sum() * p.shares)
        # Higher profits already reach owners as dividends, so only the gap between price and value is new to
        # them. They treat part of it as lasting and react slowly.
        lasting = p.lasting_share * (self.wealth - float(self.value.sum()))
        self.extra_wealth += (1 - p.wealth_habit ** (1 / 3)) * (lasting - self.extra_wealth)

    def _plan_spending(self):
        plan = super()._plan_spending()
        if not (self.open and self.p.wealth_link):
            return plan
        # Owners spend a little more after share prices rise and a little less after they fall.
        cash = self.accounts.households
        change = self.p.wealth_link / 12 * self.extra_wealth / max(int(cash.sum()), 1)
        level = self.price[self.sellers].mean(axis=1)
        plan = plan + np.floor(change * cash / level * 1000 / DAYS).astype(np.int64)
        return np.clip(plan, 0, np.floor(cash / level * 1000 / DAYS)).astype(np.int64)

    def step(self):
        super().step()
        self._share_month()
        if self.open:
            row = (self.index, float(self.value.sum()), float(self.gap.mean()), 1 - self.valuers, self.capital,
                   self.unfilled[0] / max(self.unfilled[1], 1), float(sum(self.reports[-12:]).sum()), self.persistence,
                   self.real_rate, self.wealth, float(self.dividend[:self.shops].sum()))
        else:
            row = (np.nan,) * 11
        self.history[-1] = self.history[-1] + row
