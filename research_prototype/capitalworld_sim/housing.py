"""Stage 4 virtual economy: homes, rent and mortgages.

Rules follow the Bank of England's agent-based housing model: Baptista and others (2016),
doi:10.2139/ssrn.2850414, and Carro and others (2022), Bank of England Staff Working Paper 976,
with the values its authors published for the United Kingdom at github.com/INET-Complexity/housing-model.
Changes are marked ADAPTED. Nothing here is calibrated to Malaysia.
"""

from dataclasses import dataclass

import numpy as np

from .credit import BankAccounts
from .equity import EquityParams, ShareEconomy

NOBODY = -1
PLAYER = -2             # stage 6


@dataclass(frozen=True)
class HousingParams(EquityParams):
    homes_open: int = 240             # month in which the home market opens
    homes: float = 0.95               # ADAPTED: homes per household; the source has 0.86
    bands: int = 10                   # quality bands; the source has 48
    first_price: float = 4.9          # ADAPTED: opening average price, in years of average income
    owners: float = 0.70              # ADAPTED: households that own their home at the start
    # Buying
    wish_scale: float = 4.9           # wanted price of a household with average income, in years of income
    wish_power: float = 0.789
    wish_mean: float = -0.0177
    wish_spread: float = 0.41
    trend_weight: float = 0.44        # expected growth = weight x past yearly growth + constant
    trend_base: float = -0.007
    trend_years: int = 4              # ADAPTED: the source looks back 2 years, which made booms far too large here
    choice: float = 30.0              # strength of the buy or rent choice, for costs in average yearly incomes
    rent_dislike: float = 0.4
    # Selling
    hold_years: float = 17.0
    markup: float = 0.041
    markup_spread: float = 0.073
    cut_chance: float = 0.0703
    cut_mean: float = 1.453           # log of the size of a price cut, in percent
    cut_spread: float = 0.707
    hurry_after: int = 6              # ADAPTED: months unsold after which a seller cuts the price more often
    hurry_chance: float = 0.4         # ADAPTED: monthly chance of a cut from then on
    bid_up: float = 1.0746
    memory: float = 0.5               # share of the old average price kept at each sale, by band
    # Renting
    rent_scale: float = 0.245         # wanted rent of a household with average income, as a share of it
    rent_power: float = 0.346
    rent_markup: float = 0.022
    rent_spread: float = 0.059
    rent_cut: float = 0.05            # monthly fall in the asking rent of an empty home (2016 version)
    lease: tuple = (12, 24)
    first_yield: float = 0.05
    first_debt: float = 0.6           # ADAPTED: opening mortgages of new owners, as a share of the price
    # Landlords
    landlords: float = 0.10           # ADAPTED: households that may invest in homes, all with above-average means
    landlord_choice: float = 100.0
    gain_weights: tuple = (0.1, 0.5, 0.9)
    gain_shares: tuple = (0.4927, 0.3615, 0.1458)
    # Mortgages
    max_ltv: float = 0.9
    max_lti: float = 5.6
    max_payment: float = 0.4
    payment_test: float = 0.03        # ADAPTED: payments must stay affordable if the rate rises this much (Bank of England rule, 2014)
    landlord_ltv: float = 0.75
    rent_cover: float = 1.2
    stress_rate: float = 0.05         # rent must cover interest at no less than this rate (2016 version)
    term: int = 300
    home_margin: float = 0.015        # ADAPTED: mortgage rate above the policy rate
    savings_gap: float = 0.005        # ADAPTED: savings rate below the policy rate
    home_weight: float = 0.35         # share of the capital needed for a business loan, Basel II weight
    # ADAPTED: missed payments and leaving
    patience: int = 12                # missed payments before the bank takes the home
    rent_patience: int = 2
    try_selling: int = 3              # missed payments before the owner tries to sell, if the price would clear the loan
    forced_discount: float = 0.27     # price cut on homes the bank sells, Campbell and others (2011)
    crisis: float = 0.05              # ADAPTED: yearly chance of a personal crisis such as illness or divorce
    crisis_cost: float = 0.8         # ADAPTED: share of income it takes while it lasts, and of money at hand and savings at the start
    crisis_months: tuple = (6, 24)
    leave_years: float = 50.0         # average time until a new household takes the place of an old one
    save_share: float = 0.10          # ADAPTED: income that households without their own home set aside for one
    save_target: float = 0.2          # ADAPTED: share of the wanted price they aim to hold
    keep_months: float = 3.0          # months of income kept back when buying


class HomeAccounts(BankAccounts):
    """Adds savings from home sales, which the bank owes, and mortgages, which it owns, one per home."""

    @classmethod
    def extend(cls, books, homes):
        books.__class__ = cls
        books.savings = np.zeros(books.households.size, np.int64)
        books.mortgages = np.zeros(homes, np.int64)
        books._open()
        return books

    def _open(self):
        super()._open()
        if hasattr(self, "savings"):
            self.home_opening = self.savings.copy(), self.mortgages.copy()
            self.home_flow = [np.zeros_like(self.savings), np.zeros_like(self.mortgages)]

    def home(self, name, cash=0, savings=0, mortgages=0, equity=0, issued=0):
        """Record a payment. Money owed to households plus bank equity must change by as much as mortgages."""
        c, s, m = (np.broadcast_to(np.asarray(v, np.int64), x.shape) for v, x in
                   ((cash, self.households), (savings, self.savings), (mortgages, self.mortgages)))
        if int(c.sum()) + int(s.sum()) + int(equity) != int(m.sum()) + int(issued):
            raise ValueError(f"{name} does not balance")
        self.households += c
        self.savings += s
        self.mortgages += m
        self.equity += int(equity)
        self.issued += int(issued)               # money from or to the player, stage 6
        self.home_flow = [self.home_flow[0] + s, self.home_flow[1] + m]
        self.other[1] += int(equity)
        old = self.flows.get(name, (0, 0))
        self.flows[name] = (old[0] + c, old[1])

    def close_month(self):
        if hasattr(self, "savings"):
            if (not np.array_equal(self.savings, self.home_opening[0] + self.home_flow[0])
                    or not np.array_equal(self.mortgages, self.home_opening[1] + self.home_flow[1])
                    or min(self.savings.min(), self.mortgages.min()) < 0):
                raise ArithmeticError("home savings or mortgages do not match their flows")
            extra = int(self.savings.sum()) - int(self.mortgages.sum())
            self.issued -= extra                 # the parent class checks everything else
            try:
                deposits = int(self.households.sum() + self.firms.sum())
                if deposits + self.equity != int(self.loans.sum()) + self.debt + self.issued:
                    raise ArithmeticError("the bank's balance sheet does not balance")
                super().close_month()
            finally:
                self.issued += extra
        else:
            super().close_month()


def payment(debt, yearly_rate, months):
    """Level monthly payment that clears a debt over the months left."""
    i = yearly_rate / 12
    months = np.maximum(months, 1)
    return debt / months if i < 1e-9 else debt * i / (1 - (1 + i) ** -months)


def largest_loan(monthly, yearly_rate, months):
    i = yearly_rate / 12
    return monthly * months if i < 1e-9 else monthly * (1 - (1 + i) ** -months) / i


class HousingEconomy(ShareEconomy):
    COLUMNS = ShareEconomy.COLUMNS + ("home_price", "home_rent", "home_sales", "months_listed", "owner_share", "renter_share",
                                      "landlord_homes", "empty_homes", "mortgages", "home_savings", "new_mortgages", "arrears",
                                      "taken_homes", "home_losses", "expected_growth", "mortgage_rate", "home_income", "new_ltv",
                                      "new_lti", "first_buyers")

    def __init__(self, params=HousingParams(), seed=0, productivity=None):
        super().__init__(params, seed, productivity)
        self.chance = np.random.default_rng([seed, 4])
        self.homes_ready = False
        self.year_income = self.last_income.astype(float)

    def home_capital(self):
        if not self.homes_ready:
            return 0
        return int(self.p.bank_capital * self.p.home_weight * int(self.accounts.mortgages.sum()))

    # --- opening --------------------------------------------------------------------
    def open_homes(self):
        p, rng, books = self.p, self.chance, self.accounts
        H, N = p.households, round(p.households * p.homes)
        means = 12 * self.year_income
        self.base_income = float(means.mean())
        band = np.arange(N) * p.bands // N
        z = (np.arange(p.bands) + 0.5) / p.bands
        from scipy.special import ndtri
        # ADAPTED: home values are spread as widely as the prices households want to pay. With United Kingdom
        # incomes this gives about the 0.64 the source uses; incomes here are more equal.
        incomes = np.log(np.maximum(means, 0.1 * self.base_income))
        worth = np.exp(np.hypot(p.wish_power * incomes.std(), p.wish_spread) * ndtri(z))
        self.quality = band                                       # 0 is the cheapest band
        self.base_price = worth / worth.mean() * p.first_price * self.base_income
        self.base_rent = self.base_price * p.first_yield / 12
        self.levels_now, self.rents_now = np.ones(p.bands), np.ones(p.bands)     # price and rent of each band against its opening value
        self.level = self.rent_level = 1.0
        self.levels = [1.0] * (12 * (p.trend_years + 1) + 3)
        self.owner = np.full(N, NOBODY)
        self.tenant = np.full(N, NOBODY)                          # who rents it
        self.home = np.full(H, NOBODY)                            # where each household lives
        # Better-off households own better homes, with some disorder.
        rank = (np.log(means + 1) + rng.normal(0, 0.3, H)).argsort()
        able = np.flatnonzero(means >= np.median(means))
        self.landlord = np.zeros(H, bool)
        self.landlord[rng.choice(able, round(p.landlords * H), replace=False)] = True
        self.gain_weight = rng.choice(p.gain_weights, H, p=np.array(p.gain_shares) / sum(p.gain_shares))
        buyers = np.sort(rng.permutation(H)[:round(p.owners * H)])
        place = np.empty(H, int)
        place[rank] = np.arange(H)
        buyers = buyers[place[buyers].argsort()]
        lived = np.sort(rng.choice(N, buyers.size, replace=False))
        self.owner[lived], self.home[buyers] = buyers, lived
        rest = np.flatnonzero(self.owner < 0)
        self.owner[rest] = rng.choice(np.flatnonzero(self.landlord), rest.size)
        self.months_left = np.zeros(N, int)
        age = rng.integers(0, p.term, N)
        self.months_left[:] = p.term - age
        self.ask, self.listed = np.zeros(N, np.int64), np.zeros(N, int)
        self.rent_ask, self.rent = np.zeros(N, np.int64), np.zeros(N, np.int64)
        self.lease_left, self.missed, self.missed_rent = np.zeros(N, int), np.zeros(N, int), np.zeros(N, int)
        self.rent_ask[rest] = np.maximum(self.base_rent[band[rest]], 1)
        HomeAccounts.extend(books, N)
        first = np.round(p.first_debt * self.base_price[band] * (1 - age / p.term)).astype(np.int64)
        first = np.minimum(first, 2.5 * means[self.owner]).astype(np.int64)
        capital = int(p.bank_capital * p.home_weight * int(first.sum()))
        pot = int(first.sum()) - capital
        weight = books.households / max(int(books.households.sum()), 1)
        saved = np.floor(pot * weight).astype(np.int64)
        saved[int(weight.argmax())] += pot - int(saved.sum())
        books.home("opening mortgages", 0, saved, first, capital)
        self.homes_ready = True

    # --- prices and expectations ----------------------------------------------------
    def home_price(self, band=None):
        band = self.quality if band is None else band
        return self.base_price[band] * self.levels_now[band]

    def expected_growth(self):
        p, n = self.p, 12 * self.p.trend_years
        now, then = np.mean(self.levels[-3:]), np.mean(self.levels[-3 - n:-n])
        return p.trend_weight * ((now / then) ** (1 / p.trend_years) - 1) + p.trend_base

    def _means(self, h):
        """Money a household can put into a home."""
        books = self.accounts
        spare = books.households[h] - np.ceil(self.p.keep_months * self.year_income[h]).astype(np.int64)
        return int(books.savings[h] + max(int(spare), 0))

    def _budget(self, h, invest):
        """Highest price a household can pay, given its means and the bank's limits."""
        p, w, y = self.p, self._means(h), 12 * self.year_income[h]
        if invest:
            top = w / (1 - p.landlord_ltv)
            cover = self._cover() * self.home_credit(h)
            return min(top, w / (1 - cover))
        owed = sum(payment(int(self.accounts.mortgages[k]), self.mortgage_rate, self.months_left[k]) for k in np.flatnonzero(self.owner == h))
        loan = self.home_credit(h) * min(p.max_lti * y, largest_loan(max(p.max_payment * y / 12 - owed, 0), self.mortgage_rate + p.payment_test, p.term))
        return min(w + loan, w / max(1 - p.max_ltv, 0.01))

    def home_credit(self, h):
        """1 when the household's bank is making home loans, 0 when it is not. Stage 5 uses it."""
        return 1

    def _cover(self):
        """Largest landlord loan, as a share of the price, that the rent supports."""
        p = self.p
        return min(p.landlord_ltv, self._yield() / (p.rent_cover * max(self.mortgage_rate, p.stress_rate)))

    # --- selling --------------------------------------------------------------------
    def _list(self, k, cut=0.0):
        p = self.p
        price = self.home_price(self.quality[k]) * np.exp(self.chance.normal(p.markup, p.markup_spread) - cut)
        self.ask[k], self.listed[k] = max(int(price), 1), 0

    def _sellers(self, growth):
        p, rng, books = self.p, self.chance, self.accounts
        N = self.owner.size
        lived_in = np.zeros(N, bool)
        lived_in[self.home[self.home >= 0]] = True
        owned = (self.owner >= 0) & (self.ask == 0)
        own_use = np.zeros(N, bool)
        at_home = np.flatnonzero(self.home >= 0)
        mine = at_home[self.owner[self.home[at_home]] == at_home]
        own_use[self.home[mine]] = True
        for k in np.flatnonzero(owned & own_use & (rng.random(N) < 1 / (12 * p.hold_years))):
            self._list(k)
        # Landlords compare the return on their equity with the cost of the loan.
        let = np.flatnonzero(owned & ~own_use)
        if let.size:
            price = self.home_price()[let]
            equity = np.maximum(price - books.mortgages[let], 0.05 * price)
            weight = self.gain_weight[self.owner[let]]
            gain = price / equity * (weight * growth + (1 - weight) * self._yield())
            gain -= books.mortgages[let] * self.mortgage_rate / equity
            keep = (1 / (1 + np.exp(-np.clip(p.landlord_choice * gain, -500, 500)))) ** (1 / 12)
            out = ~self.landlord[self.owner[let]]                    # heirs who are not landlords sell
            for k in let[(rng.random(let.size) > keep) | out]:
                self._list(k)
        # Price cuts, and sellers who would not clear their loan give up.
        on = np.flatnonzero(self.ask > 0)
        self.listed[on] += 1
        cut = on[(rng.random(on.size) < np.where(self.listed[on] > p.hurry_after, max(p.hurry_chance, p.cut_chance), p.cut_chance)) & (self.listed[on] > 1)]
        self.ask[cut] = np.maximum(self.ask[cut] * (1 - np.minimum(np.exp(rng.normal(p.cut_mean, p.cut_spread, cut.size)) / 100, 0.9)), 1)
        under = on[(self.ask[on] < books.mortgages[on]) & (self.owner[on] != NOBODY) & (self.missed[on] < p.patience)]
        self.ask[under] = 0

    def _yield(self):
        return 12 * self.rent_level * self.base_rent.sum() / (self.level * self.base_price.sum())

    # --- buying ---------------------------------------------------------------------
    def _bids(self, growth):
        """Pairs of household, highest price and whether it is an investment."""
        p, rng = self.p, self.chance
        unit = 12 * float(self.year_income.mean())
        bids = []
        # What a home of each band costs today: the usual price, or less if someone asks for less.
        cost_now = self.base_price * self.levels_now
        on = np.flatnonzero(self.ask > 0)
        np.minimum.at(cost_now, self.quality[on], self.ask[on])
        for h in np.flatnonzero((self.home < 0) & (self.settled <= 0)):
            y = 12 * self.year_income[h]
            top = self._budget(h, False)
            wish = p.wish_scale * unit * (y / unit) ** p.wish_power * np.exp(rng.normal(p.wish_mean, p.wish_spread))
            price = min(wish, top)
            can = np.flatnonzero(cost_now <= price)
            if not can.size:
                continue
            rent = 12 * self.base_rent[can[-1]] * self.rents_now[can[-1]] * (1 + p.rent_dislike)
            loan = max(price - self._means(h), 0)
            cost = 12 * payment(loan, self.mortgage_rate, p.term) - price * growth
            if self.landlord[h] or rng.random() < 1 / (1 + np.exp(-np.clip(p.choice * (rent - cost) / unit, -500, 500))):
                bids.append((h, price, False))
        for h in np.flatnonzero(self.landlord & (self.home >= 0)):
            if self.owner[self.home[h]] != h:
                continue
            top = self._budget(h, True)
            if top < cost_now.min():
                continue
            down = max(top * (1 - p.landlord_ltv), 1)
            value = top / down * (self.gain_weight[h] * growth + (1 - self.gain_weight[h]) * self._yield()) - (top - down) * self.mortgage_rate / down
            value -= self.policy + p.premium                  # ADAPTED: they could buy shares instead
            yearly = 1 / (1 + np.exp(-np.clip(p.landlord_choice * value, -500, 500)))
            if rng.random() < 1 - (1 - yearly) ** (1 / 12):
                bids.append((h, top, True))
        return bids

    def _auction(self, bids, asks, quality, best_yield=None):
        """Buyers go to the best home they can afford. Where several meet, the seller raises the price a little."""
        rng, sold = self.chance, []
        asks = asks.astype(float)
        open_, left = asks > 0, list(bids)
        while left and open_.any():
            on = np.flatnonzero(open_)
            groups, stay = {}, []
            for bid in left:
                can = on[asks[on] <= bid[1]]
                if not can.size:
                    continue
                if bid[2]:                                           # landlords want the highest rent for the price
                    k = can[(best_yield[can] / asks[can]).argmax()]
                else:
                    top = can[quality[can] == quality[can].max()]
                    k = top[asks[top].argmin()]
                groups.setdefault(int(k), []).append(bid)
            if not groups:
                break
            for k, rivals in groups.items():
                price = asks[k]
                if len(rivals) > 1:
                    raised = price * self.p.bid_up ** min(rng.geometric(1 / len(rivals)) - 1, 10)
                    able = [b for b in rivals if b[1] >= raised]
                    if able:
                        price = raised
                    else:
                        able, price = [max(rivals, key=lambda b: b[1])], max(b[1] for b in rivals)
                else:
                    able = rivals
                win = able[rng.integers(len(able))]
                sold.append((k, win, int(price)))
                open_[k] = False
                stay += [b for b in rivals if b is not win]
            left = stay
        return sold

    def _transfer(self, k, h, price, invest):
        p, books = self.p, self.accounts
        seller, debt = self.owner[k], int(books.mortgages[k])
        saved, cash = int(books.savings[h]), self._means(h)
        loan = max(price - cash, 0)
        most = int(price * self.home_credit(h) * (self._cover() if invest else p.max_ltv))
        if invest and saved < price:                                  # landlords use the largest loan
            loan = max(loan, min(most, price))
        loan = min(loan, most)
        own = price - loan
        from_saved = min(own, saved)
        from_cash = own - from_saved
        if from_cash > books.households[h]:
            return False
        s, c, m = np.zeros_like(books.savings), np.zeros_like(books.households), np.zeros_like(books.mortgages)
        s[h] -= from_saved
        c[h] -= from_cash
        m[k] = loan - debt
        gap = price - debt
        lost = outside = 0
        to = self.former[k] if seller == NOBODY else seller           # the bank sells a home it took: surplus to the old owner
        if gap >= 0 and to == PLAYER:
            outside = gap
        elif gap >= 0:
            s[to] += gap
        else:
            lost = -gap
        books.home_sold = k
        books.home("home sale", c, s, m, -lost, -outside)
        if to == PLAYER:
            self._player_sold(k, price, debt, outside)
        self.from_hand += from_cash
        self.losses += lost
        if seller >= 0 and self.home[seller] == k and self.tenant[k] != seller:
            self.home[seller] = NOBODY
        if not invest and self.tenant[k] >= 0:
            self.home[self.tenant[k]] = NOBODY
            self._end_lease(k)
        if not invest and self.home[h] >= 0:
            self._end_lease(self.home[h])
        self.owner[k], self.ask[k], self.missed[k], self.months_left[k] = h, 0, 0, p.term
        if invest:
            if self.tenant[k] < 0:
                self._offer_rent(k)
        else:
            self.home[h], self.rent_ask[k] = k, 0
        self.lent += loan
        if loan:
            self.loan_facts.append((loan / price, loan / max(12 * self.year_income[h], 1), invest))
        return True

    def _player_sold(self, k, price, debt, received):
        """Stage 6."""

    def _learn(self, levels, base, band, price):
        levels[band] = self.p.memory * levels[band] + (1 - self.p.memory) * price / base[band]

    def _sell_homes(self, growth):
        bids = self._bids(growth)
        self.lent, self.loan_facts, done = 0, [], []
        for k, (h, _, invest), price in self._auction(bids, self.ask, self.quality, (self.base_rent * self.rents_now)[self.quality]):
            if not invest and self.home[h] >= 0 and self.owner[self.home[h]] == h:
                continue
            if self._transfer(k, h, price, invest):
                done.append(k)
                self._learn(self.levels_now, self.base_price, self.quality[k], price)
        self.sales = len(done)
        self.level = float((self.levels_now * self.base_price).sum() / self.base_price.sum())
        self.levels.append(self.level)

    # --- renting --------------------------------------------------------------------
    def _offer_rent(self, k):
        p = self.p
        self.rent_ask[k] = max(int(self.base_rent[self.quality[k]] * self.rents_now[self.quality[k]] * np.exp(self.chance.normal(p.rent_markup, p.rent_spread))), 1)

    def _end_lease(self, k):
        self.tenant[k], self.rent[k], self.lease_left[k], self.missed_rent[k] = NOBODY, 0, 0, 0

    def _let_homes(self):
        p, rng = self.p, self.chance
        ended = np.flatnonzero((self.tenant >= 0) & (self.lease_left <= 0))
        for k in ended:
            self.home[self.tenant[k]] = NOBODY
            self._end_lease(k)
        lived_in = np.zeros(self.owner.size, bool)
        lived_in[self.home[self.home >= 0]] = True
        vacant = (self.owner != NOBODY) & ~lived_in                    # ADAPTED: homes for sale can be let meanwhile
        self.rent_ask[~vacant] = 0
        new = np.flatnonzero(vacant & (self.rent_ask == 0))
        cut = np.flatnonzero(vacant & (self.rent_ask > 0))
        self.rent_ask[cut] = np.maximum(self.rent_ask[cut] * (1 - p.rent_cut), 1)
        for k in new:
            self._offer_rent(k)
        unit = 12 * float(self.year_income.mean())
        seekers = np.flatnonzero(self.home < 0)
        bids = [(h, min(p.rent_scale * unit / 12 * (12 * self.year_income[h] / unit) ** p.rent_power, 0.5 * self.year_income[h]), False)
                for h in rng.permutation(seekers)]
        for k, (h, _, _), rent in self._auction(bids, self.rent_ask, self.quality):
            self.tenant[k], self.home[h], self.rent[k], self.rent_ask[k] = h, k, rent, 0
            self.lease_left[k] = rng.integers(p.lease[0], p.lease[1] + 1)
            self._learn(self.rents_now, self.base_rent, self.quality[k], rent)
        self.rent_level = float((self.rents_now * self.base_rent).sum() / self.base_rent.sum())

    def _crises(self):
        """Illness, divorce and the like take most of a household's income and money. Those who provide help,
        care and services are paid, so nothing leaves the economy."""
        p, rng, books = self.p, self.chance, self.accounts
        self.trouble = np.maximum(self.trouble - 1, 0)
        new = (rng.random(p.households) < p.crisis / 12) & (self.trouble == 0)
        self.trouble[new] = rng.integers(p.crisis_months[0], p.crisis_months[1] + 1, int(new.sum()))
        hit = self.trouble > 0
        bill = np.floor(p.crisis_cost * np.where(new, books.households, np.maximum(self.earned, 0) * hit)).astype(np.int64)
        bill = np.minimum(bill, books.households)
        saved = np.floor(p.crisis_cost * books.savings * new).astype(np.int64)
        total, others = int(saved.sum()), books.savings - saved      # paid from savings into the savings of others
        if total and int(others.sum()):
            got = np.floor(total * (others / int(others.sum()))).astype(np.int64)
            got[int(others.argmax())] += total - int(got.sum())
            books.home("crisis: savings", 0, got - saved)
        paid = self._to_owners(int(bill.sum())) if bill.any() else np.zeros_like(bill)
        books.home("crisis: costs", paid - bill)
        self.crisis_change = np.where(hit, -p.crisis_cost * np.maximum(self.earned, 0), 0.0) + paid * float(
            (p.crisis_cost * np.maximum(self.earned, 0) * hit).sum() / max(int(bill.sum()), 1))

    # --- payments -------------------------------------------------------------------
    def _pay_homes(self):
        p, books = self.p, self.accounts
        H = p.households
        # Rent, from tenants' money at hand.
        let = np.flatnonzero(self.tenant >= 0)
        self.missed_rent[let] = np.where(books.households[self.tenant[let]] >= self.rent[let], 0, self.missed_rent[let] + 1)
        paid = np.minimum(self.rent[let], books.households[self.tenant[let]])
        move = np.zeros(H, np.int64)
        np.add.at(move, self.tenant[let], -paid)
        inside = self.owner[let] >= 0
        np.add.at(move, self.owner[let][inside], paid[inside])
        self.player_rent = int(paid[~inside].sum())
        books.home("rent", move, issued=-self.player_rent)
        change = move.astype(float)
        self.lease_left[let] -= 1
        for k in let[self.missed_rent[let] >= p.rent_patience]:
            self.home[self.tenant[k]] = NOBODY
            self._end_lease(k)
        # Mortgages: interest first, then principal, from money at hand and then savings.
        owed = np.flatnonzero((books.mortgages > 0) & (self.owner >= 0))
        debt = books.mortgages[owed]
        interest = np.ceil(debt * self.mortgage_rate / 12).astype(np.int64)
        due = np.minimum(np.ceil(payment(debt.astype(float), self.mortgage_rate, self.months_left[owed])).astype(np.int64), debt + interest)
        c, s, m, earned = np.zeros(H, np.int64), np.zeros(H, np.int64), np.zeros_like(books.mortgages), 0
        paid_in = np.zeros_like(books.mortgages)
        for k, full, i in zip(owed, due, interest):
            h = self.owner[k]
            a = min(int(full), int(books.households[h] + c[h]))
            b = min(int(full) - a, int(books.savings[h] + s[h]))
            c[h] -= a
            s[h] -= b
            change[h] -= a + b
            gain = min(a + b, int(i))
            earned += gain
            m[k] -= a + b - gain
            paid_in[k] = gain
            self.missed[k] = 0 if a + b >= full else self.missed[k] + 1
        books.interest_by_home = paid_in
        books.home("mortgage payments", c, s, m, earned)
        repaid = -int(m.sum())
        self.months_left[owed] = np.maximum(self.months_left[owed] - 1, 1)
        # Interest on savings, and a slow release of savings into spending money.
        rate = max(self.policy - p.savings_gap, 0)
        got = np.floor(books.savings * rate / 12).astype(np.int64)
        got = got if int(got.sum()) <= max(books.equity, 0) else got * 0
        settled = np.zeros(H, bool)
        housed = np.flatnonzero(self.home >= 0)
        settled[housed] = self.owner[self.home[housed]] == housed
        want = p.save_target * p.wish_scale * 12 * self.year_income
        spare = np.maximum(books.savings - np.where(settled, 0, want), 0)
        aside = np.floor(np.clip(np.minimum(p.save_share * self.year_income, want - books.savings), 0, books.households)).astype(np.int64) * ~settled
        # ADAPTED: savings mature as home loans are repaid, so the home market moves spending money between
        # households but does not drain it from the economy or pour new money into it.
        due = self.from_hand + repaid + int(aside.sum()) + int(got.sum())
        out = np.floor(spare * min(due / max(float(spare.sum()), 1.0), 1.0)).astype(np.int64) - aside
        books.home("savings interest", 0, got, 0, -int(got.sum()))
        books.home("savings released", out, -out)
        change -= aside
        self.home_change = change + self.crisis_change
        # The bank takes homes after too many missed payments.
        for k in np.flatnonzero((self.missed == p.try_selling) & (self.owner >= 0) & (self.ask == 0)):
            if self.home_price()[k] > books.mortgages[k]:
                self._list(k)
        for k in np.flatnonzero((self.missed >= p.patience) & (self.owner >= 0)):
            self.former[k] = self.owner[k]
            if self.home[self.owner[k]] == k:
                self.home[self.owner[k]] = NOBODY
            self.owner[k] = NOBODY
            if self.tenant[k] >= 0:
                self.home[self.tenant[k]] = NOBODY
                self._end_lease(k)
            self._list(k, -np.log(1 - p.forced_discount))
            self.rent_ask[k] = 0
            self.taken += 1

    def _renew(self):
        """Old households leave. Their home and savings pass to another household, a new one takes the job and money at hand."""
        p, rng, books = self.p, self.chance, self.accounts
        for h in np.flatnonzero(rng.random(p.households) < 1 / (12 * p.leave_years)):
            heir = int(rng.integers(p.households - 1))
            heir += heir >= h
            s = np.zeros_like(books.savings)
            s[heir], s[h] = books.savings[h], -books.savings[h]
            books.home("inheritance", 0, s)
            # Someone can come to own the home they rent, so look at the lease and not at the owner.
            if self.home[h] >= 0 and self.tenant[self.home[h]] == h:
                self._end_lease(self.home[h])
            self.home[h] = NOBODY
            mine = self.owner == h
            self.owner[mine] = heir

    # --- the month ------------------------------------------------------------------
    def _home_month(self):
        p = self.p
        self.year_income += (np.maximum(self.last_income, 0) - self.year_income) / 12
        if self.month < p.homes_open:
            return
        self.mortgage_rate = self.policy + p.home_margin
        if not self.homes_ready:
            self.open_homes()
            self.former = np.full(self.owner.size, 0)
            self.settled = np.zeros(p.households)
            self.trouble = np.zeros(p.households, int)
        self.taken = self.losses = self.from_hand = 0
        self.earned = self.last_income.copy()
        growth = self.growth = self.expected_growth()
        self._renew()
        self._sellers(growth)
        self._sell_homes(growth)
        self._let_homes()
        self._crises()
        self._pay_homes()
        self.accounts.close_month()
        self.last_income = np.maximum(self.last_income + self.home_change, 0)

    def step(self):
        super().step()
        self._home_month()
        if not self.homes_ready:
            row = (np.nan,) * 20
        else:
            books, N, H = self.accounts, self.owner.size, self.p.households
            on, living = self.ask > 0, np.flatnonzero(self.home >= 0)
            own = int((self.owner[self.home[living]] == living).sum())
            facts = np.array([f[:2] for f in self.loan_facts if not f[2]]).reshape(-1, 2)
            unit = 12 * float(self.year_income.mean())
            row = (self.level, self.rent_level, self.sales, float(self.listed[on].mean()) if on.any() else 0.0, own / H,
                   (living.size - own) / H, (np.count_nonzero(self.owner >= 0) - own) / N, 1 - living.size / N,
                   books.mortgages.sum() / (unit * H), books.savings.sum() / (unit * H), self.lent / (unit * H),
                   float(((self.missed > 0) & (books.mortgages > 0)).sum() / max((books.mortgages > 0).sum(), 1)), self.taken,
                   self.losses / (unit * H), self.growth, self.mortgage_rate, unit,
                   float(facts[:, 0].mean()) if facts.size else np.nan, float(facts[:, 1].mean()) if facts.size else np.nan, len(facts))
        self.history[-1] = self.history[-1] + row
