"""One saved game: the economy, the player's actions, and the figures that the screens show.

Every number comes from the engine. This file only asks it to act and copies the results.
"""
from dataclasses import asdict

import numpy as np

from capitalworld_sim.ledger import RealEvent
from capitalworld_sim.player import PLAYER, PlayerEconomy
from game import UserError
from game.news import events

JOIN = 360                    # month of the economy at which the player joins
SHOWN = 24                    # months of share prices sent to the screens
SERIES = ("unemployment", "price", "output", "policy_rate", "investment", "home_price", "loan_rate")
# Made-up monthly bills, as a share of the usual amount.
UNEVEN = (0.96, 0.92, 1.04, 0.99, 0.89, 1.14, 0.97, 0.93, 1.03, 0.95, 1.00, 1.18)
RESULTS = ("dividends", "rent", "gains", "interest", "costs", "loan_loss")
NAMES = """Harbour Kite Lumen Sago Alder Banyan Cove Dune Ember Fern Garnet Hazel Indigo Juniper Kestrel Linden Maple Nectar Opal Pebble
Quill Raven Sable Tamarind Umber Violet Willow Yarrow Zephyr Acorn Beacon Cedar Delta Echo Fjord Grove Heron Iris Jasmine Karst
Lotus Meadow Nimbus Orchid Pine Quartz Reef Saffron Teak Upland Vale Wren Yew Zinnia Anchor Birch Coral Dahlia Elm Flint
Glade Hibiscus Islet Jade Kelp Lagoon Mango Nutmeg Olive Pepper Quince Ridge Slate Tern Urchin Verbena Walnut Aster Basil Clove
Dove Eider Fig Ginger Heath Ivy Jackal Kapok Lark Mulberry Nest Osprey Pearl Rosella Sorrel Thistle Tulip Vine Wattle Zircon""".split()
PLAIN = {
    "not enough virtual cash": "You don't have enough virtual cash for this.",
    "clear the sync balance before new virtual purchases": "Part of a large real bill is still waiting. Later income clears it first, and then you can buy again.",
    "this company is not listed yet": "This company is too new. You can buy it after a year of its own accounts.",
    "the most homes one player can own": "You already own the most homes one player can have.",
    "this home is not for sale": "This home is no longer for sale.",
    "the bank does not lend this much": "The bank doesn't lend this much for this home.",
}


def new_economy(seed, progress=lambda part: None):
    economy = PlayerEconomy(seed=seed)
    for month in range(0, JOIN, 10):
        progress(month / JOIN)
        economy.run(10)
    economy.join()
    return economy


class World:
    def __init__(self, seed, pay, bills, start, progress=lambda part: None, linked=False):
        """Pay, bills and starting money are made up, in sen. A linked game takes no made-up money: `receive` brings the records."""
        self.linked, self.feed, self.seq, self.received = linked, None, 0, 0
        self.seed, self.pay, self.bills = seed, pay, bills
        self.e = new_economy(seed, progress)
        self.played, self.revision = 0, 0
        self.actions, self.log, self.news = [], [], []
        self.even, self.worths, self.shop_profits = [1.0], [], {}
        self.generation = [1] * self.e.shops        # a company that replaces a failed one gets a new name
        self.extras, self.records = [], 0
        self.tests = {}
        self.income = self.spent = 0
        if start and not linked:
            self._real("start", "income", start)
        self._payday()
        self.worths.append(self.e.player_worth())
        self.before = self._books()
        self.income = self.spent = 0
        self.past = self._facts([])
        self.last = None

    # --- made-up records from real life ---------------------------------------------
    def _real(self, name, kind, amount, version=1, refund_of=None):
        previous = self.e.ledger.applied.get(name)
        if not self.e.sync(RealEvent(name, version, kind, amount, refund_of)):
            return
        change = self.e.ledger.applied[name][1] - (previous[1] if previous else 0)
        if kind == "income" or (previous and previous[0].kind == "income"):
            self.income += change
        else:
            self.spent -= change

    def _payday(self):
        if self.linked:
            return
        m = self.played
        self._real(f"pay {m}", "income", self.pay)
        self._real(f"bills {m}", "expense", round(self.bills * UNEVEN[m % 12]))

    def receive(self, batch):
        """Apply new records from the finance app's inbox, in order. Each one counts once, when it arrives.

        Returns how many were new. The feed is part of each name, because a new inbox may number its records again."""
        if batch.feed != self.feed:
            self.feed, self.seq = batch.feed, 0
        new = 0
        for x in batch.events:
            if x.seq <= self.seq:
                continue
            self._real(f"{batch.feed} {x.event_id}", x.kind, x.amount_sen, x.version, x.refund_of and f"{batch.feed} {x.refund_of}")
            self.seq, new = x.seq, new + 1
        if new:
            self.e.check_player(valued=False)
            self.received += new
            self.actions.append([self.played, "receive", {"feed": batch.feed, "events": [list(x) for x in batch.events]}])
            self.revision += 1
        return new

    def real(self, kind, amount):
        if self.linked:
            raise UserError("This game takes its records from the finance app.")
        self.records += 1
        name = f"extra {self.records}"
        self._real(name, kind, amount)
        self.extras.append([name, self.played, kind, amount])

    def real_remove(self, name):
        """A correction: a higher version of the same record, marked as deleted."""
        found = next((x for x in self.extras if x[0] == name), None)
        if not found:
            raise UserError("This record was already removed.")
        self._real(name, "deleted", 0, 2)
        self.extras.remove(found)

    # --- actions ----------------------------------------------------------------------
    def act(self, what, /, **with_what):
        """Do one thing. It happens in full, or not at all."""
        try:
            text = getattr(self, what)(**with_what)
        except ValueError as error:
            raise UserError(PLAIN.get(str(error), "The economy refused this. Nothing changed.")) from error
        self.e.check_player(valued=what == "play")
        self.actions.append([self.played, what, with_what])
        self.revision += 1
        return text

    def name(self, f):
        n = self.generation[f]
        return NAMES[f] + (f" {n}" if n > 1 else "")

    def _company(self, f):
        if not 0 <= f < self.e.shops:
            raise UserError("There is no such company.")

    def trade(self, company, number):
        self._company(company)
        e, f = self.e, company
        if number < 0 and e.books.player[f] < -number:
            raise UserError("You don't hold that many shares.")
        if number > 0 and not e.listed_companies()[f]:
            raise ValueError("this company is not listed yet")
        cash = e.ledger.balances["cash"]
        done = e.trade_shares(f, number)
        if not done:
            raise UserError("Nobody can fill this order now. Try again next month.")
        value = e.to_ringgit(abs(e.ledger.balances["cash"] - cash))
        self.log.append([self.played, "buy" if done > 0 else "sell", self.name(f), abs(done), value])
        return f"{'Bought' if done > 0 else 'Sold'} {abs(done):,} shares of {self.name(f)} for V {value:,.2f}."

    def split(self):
        """The same amount in every listed company, from the cash at hand."""
        e = self.e
        if e.ledger.owed:
            raise ValueError("clear the sync balance before new virtual purchases")
        on, cash, price = np.flatnonzero(e.listed_companies()), e.ledger.balances["cash"], e.share_price()
        bought = 0
        for f in on:
            n = int(cash / on.size / price[f] / (1 + e.p.trade_cost))
            while n > 0:
                n, value, cost, _ = e.quote(int(f), n)
                if value + cost <= cash / on.size:
                    break
                n = n * 99 // 100
            if n > 0 and e.trade_shares(int(f), n):
                bought += 1
        if not bought:
            raise UserError("This is too little cash to buy a share of each company.")
        value = e.to_ringgit(cash - e.ledger.balances["cash"])
        self.log.append([self.played, "split", "", bought, value])
        return f"Split V {value:,.2f} over {bought} companies."

    def control(self, company):
        self._company(company)
        e = self.e
        if company in e.businesses:
            raise UserError("You already run this company.")
        _, value = e.control_price(company)
        e.buy_business(company)
        self.shop_profits[company] = []
        self.log.append([self.played, "control", self.name(company), 0, e.to_ringgit(value)])
        return f"You now run {self.name(company)}. Your first decisions count from next month."

    def shop(self, company, price=None, pay=None, staff=None, places=None, keep=0.0):
        b = self.e.businesses.get(company)
        if b is None:
            raise UserError("You don't control this shop.")
        b.price, b.pay, b.staff, b.work_places, b.keep_profit = price, pay, staff, places, keep
        return "Saved. These decisions count from next month."

    def home_buy(self, home, part):
        """Buy a home with a share of the largest loan the bank offers."""
        e = self.e
        if not 0 <= home < e.owner.size:
            raise UserError("There is no such home.")
        loan = e.largest_home_loan(home) * part // 100
        price = e.buy_home(home, loan)
        self.log.append([self.played, "home", "", e.to_ringgit(loan), e.to_ringgit(price)])
        return f"The home is yours, for V {e.to_ringgit(price):,.0f}."

    def _own_home(self, home):
        if home not in self.e.homes_held():
            raise UserError("This is not your home.")

    def home_sell(self, home):
        self._own_home(home)
        self.e.sell_home(home)
        return "Your home is for sale. It sells when a buyer comes, which can take months."

    def home_keep(self, home):
        self._own_home(home)
        self.e.ask[home] = 0
        return "Your home is no longer for sale."

    def play(self, months):
        """Let up to so many months pass. A long skip stops early when something serious happens."""
        first, news, count = self.before, [], 0
        for _ in range(months):
            self._month()
            count += 1
            found = events(self, self.now, self.past)
            self.news.append([self.played - 1, [x[1:] for x in found[:2]]])
            news += [[*x, self.played - 1] for x in found]
            if months > 1 and any(x[0] >= 8 for x in found):
                break
        news.sort(key=lambda x: -x[0])
        self.news = self.news[-24:]
        self.last = {"months": count, "asked": months, "bridge": self._bridge(first), "events": [x[1:] for x in news[:4]]}
        self.before, self.income, self.spent = self._books(), 0, 0

    def _month(self):
        e = self.e
        self.past = self._facts([])
        on, old, running = e.listed_companies(), e.share_price(), list(e.businesses)
        homes = set(e.homes_held().tolist())
        sales = len(e.ledger.entries)
        e.run(1)
        broke = e.monthly[-1][0] == -1
        end = np.where(broke, 0, e.share_price() + e.dividend[:e.shops] / e.p.shares)
        self.even.append(self.even[-1] * float((end[on] / old[on]).mean()))
        for f in running:
            self.shop_profits[f].append(round(e.to_ringgit(int(e.profit[f]))) if f in e.businesses else None)
        failed = [(int(f), self.name(f)) for f in np.flatnonzero(broke)]
        for f, _ in failed:
            self.generation[f] += 1
        self.played += 1
        self._payday()
        self.worths.append(e.player_worth())
        self.now = self._facts(failed)
        self.now["left"] = [["sold" if any(r == f"home {k} sold" for r, _ in e.ledger.entries[sales:]) else "taken", k]
                            for k in sorted(homes - set(e.homes_held().tolist()))]

    # --- figures ------------------------------------------------------------------------
    def _books(self):
        return {"worth": self.e.player_worth(), **{k: self.e.ledger.balances[k] for k in RESULTS}}

    def _bridge(self, first):
        """What changed the player's worth. The rows add up exactly, because the ledger does."""
        now = self._books()
        rows = [["Real income", self.income], ["Real bills", -self.spent]]
        rows += [[t, first[k] - now[k]] for t, k in (("Dividends", "dividends"), ("Rent", "rent"), ("Price changes", "gains"),
                                                    ("Loan interest", "interest"), ("Trading fees", "costs"), ("Homes lost", "loan_loss"))]
        change = now["worth"] - first["worth"]
        if sum(x for _, x in rows) != change:
            raise ArithmeticError("the month does not add up")
        R = self.e.to_ringgit
        return {"was": R(first["worth"]), "now": R(now["worth"]), "rows": [[t, R(x)] for t, x in rows if x]}

    def _shop(self, f):
        e, R, books = self.e, self.e.to_ringgit, self.e.accounts
        b = e.businesses[f]
        return {"id": f, "price": R(int(e.price[f])), "cost": R(float(e.unit_cost()[f])), "staff": int(e.staff()[f]),
                "places": float(e.machines[f] / e.place[f]), "pay": R(int(e.wage[f])), "average_pay": R(e.average_pay()),
                "income": R(int(e.income[f])), "profit": R(int(e.profit[f])), "loan": R(int(books.loans[f])), "cash": R(int(books.firms[f])),
                "typical_price": R(float(np.median(e.price[:e.shops]))), "short": bool(e.vacancy[f]), "decided": asdict(b),
                "profits": self.shop_profits[f]}

    def _facts(self, failed):
        """What the news is written from."""
        e, R = self.e, self.e.to_ringgit
        s = {c: float(e.series(c)[-1]) for c in ("unemployment", "policy_rate")}
        then = {c: float(e.series(c)[-4]) for c in s}
        return {"failed": failed, "held": {int(f): int(e.books.player[f]) for f in np.flatnonzero(e.books.player)}, "market": e.market, "series": s, "then": then,
                "stopped": int((~e.lending).sum()), "failed_banks": int(e.failed_banks.size), "shops": {f: self._shop(f) for f in e.businesses},
                "prices": [R(float(x)) for x in e.share_price()], "homes": len(e.homes_held()), "rent": R(e.ledger.balances["rent"]),
                "names": [self.name(f) for f in range(e.shops)]}

    def usual_rent(self, k):
        """Middle rent of let homes of the same quality."""
        e = self.e
        let = (e.tenant >= 0) & (e.rent > 0)
        same = let & (e.quality == e.quality[k])
        return float(np.median(e.rent[same if same.any() else let]))

    def view(self):
        """Everything the screens need, in virtual ringgit."""
        e, R = self.e, self.e.to_ringgit
        b, year = e.ledger.balances, sum(e.reports[-12:])
        sale = np.flatnonzero((e.ask > 0) & (e.owner != PLAYER))
        sale = sale[np.argsort([e.home_offer(k) for k in sale])] if sale.size else sale
        sale = np.unique(sale[np.linspace(0, sale.size - 1, min(sale.size, 8)).astype(int)]) if sale.size else sale
        sale = sorted(sale.tolist(), key=e.home_offer)
        owned = [{"k": int(k), "value": R(float(e.home_price()[k])), "loan": R(int(e.accounts.mortgages[k])),
                  "rent": R(int(e.rent[k])) if e.tenant[k] >= 0 else 0, "months_left": int(e.months_left[k]), "missed": int(e.missed[k]),
                  "ask": R(int(e.ask[k])), "listed": int(e.listed[k])} for k in e.homes_held()]
        history = [m[1] for m in e.monthly[-SHOWN - 1:-1]] + [e.share_price()]
        return {
            "revision": self.revision, "played": self.played, "seed": self.seed, "names": [self.name(f) for f in range(e.shops)],
            "fee": e.p.trade_cost, "premium": e.p.control_premium, "shares": e.p.shares, "most_homes": int(np.ceil(e.p.most_homes * e.owner.size)),
            "impact": e.p.price_multiple / e.p.shares * float(np.clip(e.dealer_capital(), 0.25, 4) ** -e.p.dealer_strain),
            "prices": [[round(R(float(x)), 4) for x in m] for m in history],
            "age": [int(min(x, 1000)) for x in e.age],
            "now": {"worth": R(e.player_worth()), **{k: R(b[k]) for k in ("cash", "shares", "homes", "home_loans", "sync_owed")},
                    "held": {int(f): int(e.books.player[f]) for f in np.flatnonzero(e.books.player)}, "off": np.flatnonzero(~e.listed_companies()).tolist(),
                    "profit": [round(R(float(x)) / e.p.shares, 4) for x in year], "debt": [round(float(x), 2) for x in e.leverage[:e.shops]],
                    "dealer": [int(x) for x in e.books.dealer], "mortgage_rate": float(e.mortgage_rate), "banks_not_lending": int((~e.lending).sum()),
                    "banks": int(e.lending.size), "shops": [self._shop(f) for f in e.businesses], "own": owned,
                    "sale": [{"k": k, "price": R(e.home_offer(k)), "loan": R(e.largest_home_loan(k)), "rent": R(self.usual_rent(k)), "months": int(e.listed[k])} for k in sale]},
            "score": np.cumprod([1.0, *(1 + np.array(e.monthly_score))]).round(5).tolist(),
            "market": np.cumprod([1.0, *(1 + np.array(e.monthly_market))]).round(5).tolist(),
            "even": [round(x, 5) for x in self.even], "worth": [round(R(x), 2) for x in self.worths],
            "series": {c: np.round(e.series(c)[-61:], 5).tolist() for c in SERIES},
            "news": self.news[-12:], "log": self.log[-8:], "last": self.last, "tests": self.tests,
            "real": {"linked": self.linked, "received": self.received, "income": self.income / 100 / self.e.unit, "spent": self.spent / 100 / self.e.unit, "pay": self.pay / 100, "bills": self.bills / 100, "this_month": round(self.bills * UNEVEN[self.played % 12]) / 100,
                     "extras": [[n, m, k, a / 100] for n, m, k, a in self.extras[-12:]]},
        }
