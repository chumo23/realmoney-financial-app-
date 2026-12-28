"""Stage 6 virtual economy: the player.

The player's money comes from an account outside the economy, fed by copies of real events. It enters
the economy only when the player buys something and leaves when the player is paid. The real side is
never written to. The player trades at the same prices and under the same lending rules as everyone else.
Buying control of a company costs a premium, after Dyck and Zingales (2004), doi:10.1111/j.1540-6261.2004.00642.x.
The rest is ACCOUNTING or marked ADAPTED or GAMEPLAY. Nothing here is calibrated to a real country.
"""

from dataclasses import dataclass, replace

import numpy as np

from .banking import split
from .housing import NOBODY, PLAYER, payment
from .innovation import GrowingEconomy, GrowthParams
from .ledger import VirtualLedger


@dataclass(frozen=True)
class PlayerParams(GrowthParams):
    usual_pay: int = 300_000          # GAMEPLAY: real sen that equal the economy's average monthly pay when the player joins
    trade_cost: float = 0.005         # UNCALIBRATED: fees and half the bid-ask spread on each share trade, as a share of its value
    control_premium: float = 0.14     # Dyck and Zingales (2004), average over 39 countries
    control: float = 0.5              # share of a company above which its owner runs it
    most_homes: float = 0.01          # GAMEPLAY: largest share of all homes one player can own
    recycle_months: float = 12.0      # ADAPTED: time over which money paid to the player returns to circulation; 0 switches it off
    learn_companies: bool = True      # investors learn which profit gaps last and which companies fail
    listing_months: int = 12          # ADAPTED: a company that replaces a failed one is listed after a year of its own accounts
    price_choice: float = 3.65        # Hottman, Redding and Weinstein (2016): average elasticity of substitution between firms, 12 product groups


@dataclass
class Business:
    """Decisions for one shop. None leaves a decision to the rule every other shop follows."""

    price: float | None = None        # price over full unit cost
    pay: float | None = None          # pay over the economy's average
    staff: int | None = None
    work_places: int | None = None    # machines aimed at, in places for one worker
    keep_profit: float = 0.0          # share of the payout that stays in the shop


class PlayerLedger(VirtualLedger):
    """Amounts are in the economy's own money, whole units. Every entry sums to zero."""

    def entry(self, reference, lines):
        if self.balances["cash"] + lines.get("cash", 0) < 0:
            raise ValueError("not enough virtual cash")
        self._post(reference, lines)
        if self.owed:
            self._move_cash(f"{reference}: settle", 0)  # money owed after real bills is cleared first

    @property
    def owed(self):
        return -self.balances["sync_owed"]


class PlayerEconomy(GrowingEconomy):
    """The economy with one player. A player who does nothing changes nothing in it."""

    def __init__(self, params=PlayerParams(), seed=0, productivity=None):
        super().__init__(params, seed, productivity)
        self.joined = False
        self.scenarios = []
        self.age = np.full(self.shops, 10 ** 6)           # months since a company replaced a failed one
        self.market = 1.0                                 # value of the whole listed market with dividends
        self.player_rent = 0

    # --- joining and the one-way link -------------------------------------------------
    def join(self):
        if not (self.open and self.homes_ready and self.banks_ready):
            raise ValueError("the player joins after the share market, homes and banks have opened")
        self.unit = max(round(self.average_pay() / self.p.usual_pay), 1)     # economy money per real sen, fixed from here on
        self.ledger = PlayerLedger()
        self.businesses = {}
        self.bought = 0                                   # assets bought since the last month end
        self.returned = 0                                 # put back into circulation by the state, less what it took out
        self.injected = self.share_money = 0              # money the player has put into the economy, net
        self.monthly_score, self.monthly_market = [], []  # returns of the player's assets and of the whole share market
        self.joined = True

    def average_pay(self):
        return float(np.average(self.wage, weights=self.staff() + 1e-9))

    def sync(self, event):
        """Apply a copy of a real event, in sen. Returns False when it changes nothing."""
        return self.ledger.sync(replace(event, amount=event.amount * self.unit))

    def _bills(self):
        """All real spending so far, less refunds."""
        return -sum(effect for event, effect in self.ledger.applied.values() if event.kind != "income")

    def to_ringgit(self, amount):
        return amount / self.unit / 100

    def _ready_to_buy(self):
        if self.ledger.owed:
            raise ValueError("clear the sync balance before new virtual purchases")

    # --- shares ---------------------------------------------------------------------
    def shares_held(self, f):
        return int(self.books.player[f])

    def listed_companies(self):
        """Investors value companies on a year of reports. Until a new one has its own, its price still shows the losses
        of the company it replaced and then rises in a way anyone could foresee, so it cannot be bought yet."""
        return self.age >= self.p.listing_months

    def quote(self, f, number):
        """Number that can be traded now, its value, the fee and the price move, for a purchase or a sale (negative)."""
        p, books = self.p, self.books
        number = int(min(number, books.dealer[f])) * int(self.age[f] >= p.listing_months) if number > 0 else -int(min(-number, books.player[f]))
        move = p.price_multiple * number / p.shares * float(np.clip(self.dealer_capital(), 0.25, 4.0) ** -p.dealer_strain)
        value = int(np.rint(abs(number) * float(self.share_price()[f]) * np.exp(move / 2)))      # half of its own effect on the price
        return number, value, int(np.ceil(p.trade_cost * value)), move

    def trade_shares(self, f, number):
        """Buy (positive) or sell at the dealer's price. The order moves the price like any other order.

        Returns the number traded: the dealer may run out of shares or cash."""
        p, books = self.p, self.books
        number, value, cost, move = self.quote(f, number)
        if not number:
            return 0
        if number > 0:
            self._ready_to_buy()
            if value + cost > self.ledger.balances["cash"]:
                raise ValueError("not enough virtual cash")
            cash = -(value + cost)
        else:
            if value > books.cash[1]:
                return 0
            cash = value - cost
        self.gap[f] += move
        books.player[f] += number
        books.dealer[f] -= number
        books.cash[1] -= cash
        books.money -= cash
        self.share_money -= cash
        self.ledger.entry(f"shares {f}", {"cash": cash, "shares": -cash - cost, "costs": cost})
        self.bought += value if number > 0 else 0
        if f in self.businesses and books.player[f] <= p.control * p.shares:
            del self.businesses[f]
        return number

    def control_price(self, f):
        """What it costs to go from the shares held to just over half of a company."""
        need = int(self.p.control * self.p.shares) + 1 - self.shares_held(f)
        return max(need, 0), int(np.rint(max(need, 0) * float(self.share_price()[f]) * (1 + self.p.control_premium)))

    def buy_business(self, f):
        """Buy just over half of a company from investors and the dealer, at the market price plus the control premium."""
        self._ready_to_buy()
        books = self.books
        need, value = self.control_price(f)
        if need:
            if self.age[f] < self.p.listing_months:
                raise ValueError("this company is not listed yet")
            held = books.investor[f] + books.dealer[f]
            if need > held or value > self.ledger.balances["cash"]:
                raise ValueError("not enough virtual cash")
            from_dealer = int(need * int(books.dealer[f]) // int(held))
            from_investors = min(need - from_dealer, int(books.investor[f]))
            from_dealer = need - from_investors
            part = value * from_dealer // need
            books.dealer[f] -= from_dealer
            books.investor[f] -= from_investors
            books.player[f] += need
            books.cash[1] += part
            books.cash[0] += value - part
            books.money += value
            self.share_money += value
            self.ledger.entry(f"business {f}", {"cash": -value, "shares": value})
            self.bought += value
        self.businesses[f] = Business()

    def _set_wages(self):
        super()._set_wages()
        if self.joined:
            for f, b in self.businesses.items():
                if b.pay is not None:
                    self.wage[f] = max(int(b.pay * self.average_pay()), 1)

    def _plan_production(self):
        super()._plan_production()
        if not self.joined:
            return
        staff = self.staff()
        for f, b in self.businesses.items():
            if b.price is not None:
                self.price[f] = max(int(b.price * float(self.unit_cost()[f])), 1)
            if b.staff is not None:
                room = (staff[f] + 1) * self.place[f] <= self.machines[f]
                self.vacancy[f], self.dismiss[f] = staff[f] < b.staff and room, staff[f] > b.staff

    def _seller_weights(self):
        """ADAPTED: customers compare a shop that the player runs with the other shops they know, by the CES demand rule.

        The other shops set prices by a rule that keeps them near cost, so their customers still choose at random. The player
        can ask any price, and without this rule customers would hardly notice a very high one."""
        if not self.joined or not self.businesses or not self.p.price_choice:
            return None
        ask = self.price[self.sellers].astype(float)
        run = np.isin(self.sellers, list(self.businesses))
        others = np.where(run, 0, ask).sum(axis=1) / np.maximum((~run).sum(axis=1), 1)
        usual = np.where(others > 0, others, ask.mean(axis=1))[:, None]
        return np.where(run, (usual / ask) ** self.p.price_choice, 1.0)

    def _owner_orders(self, want):
        if self.joined:
            for f, b in self.businesses.items():
                if b.work_places is not None:
                    want[f] = max(b.work_places * self.place[f] - self.machines[f], 0)
        return want

    def _owner_payout(self, dividend):
        if self.joined:
            for f, b in self.businesses.items():
                dividend[f] = int(dividend[f] * (1 - np.clip(b.keep_profit, 0, 1)))
        return dividend

    def _outside_dividend(self, dividend):
        if not self.joined:
            return 0
        s = self.shops
        mine = int((dividend[:s] * self.books.player // self.p.shares).sum())
        if mine:
            self.injected -= mine
            self._receive("dividends", mine)
        return mine

    # --- homes ----------------------------------------------------------------------
    def homes_held(self):
        return np.flatnonzero(self.owner == PLAYER) if self.homes_ready else np.zeros(0, int)

    def home_offer(self, k):
        """ADAPTED: other buyers see the same advert, so a home never sells to the player below its usual price."""
        return int(max(self.ask[k], np.ceil(self.home_price()[k])))

    def largest_home_loan(self, k):
        """Landlords' rule: the rent must cover the interest. The bank must also be lending."""
        bank = self.accounts.of_home[k]
        return int(self.home_offer(k) * self._cover()) if self.lending[bank] else 0

    def buy_home(self, k, loan=0):
        self._ready_to_buy()
        if self.ask[k] <= 0 or self.owner[k] == PLAYER:
            raise ValueError("this home is not for sale")
        if self.homes_held().size >= self.p.most_homes * self.owner.size:
            raise ValueError("the most homes one player can own")
        price, books, seller, debt = self.home_offer(k), self.accounts, int(self.owner[k]), int(self.accounts.mortgages[k])
        loan = int(loan)
        if not 0 <= loan <= self.largest_home_loan(k):
            raise ValueError("the bank does not lend this much")
        if price - loan > self.ledger.balances["cash"]:
            raise ValueError("not enough virtual cash")
        s, m = np.zeros_like(books.savings), np.zeros_like(books.mortgages)
        to = int(self.former[k]) if seller == NOBODY else seller
        m[k], gap = loan - debt, price - debt
        lost = max(-gap, 0)
        back = max(gap, 0) if to == PLAYER else 0
        if gap > 0 and to != PLAYER:
            s[to] = gap
        books.home_sold = k
        books.home("home sale", 0, s, m, -lost, price - loan - back)
        self.injected += price - loan - back
        if seller >= 0 and self.home[seller] == k and self.tenant[k] != seller:
            self.home[seller] = NOBODY
        self.owner[k], self.ask[k], self.missed[k], self.months_left[k] = PLAYER, 0, 0, self.p.term
        self.rent_ask[k] = 0
        self.ledger.entry(f"home {k}", {"cash": loan - price + back, "homes": price, "home_loans": -loan, "loan_loss": -back})
        self.bought += price
        return price

    def sell_home(self, k, ask=None):
        """List a home. It sells in the monthly market like any other, and the agent cuts the price if it does not."""
        if self.owner[k] != PLAYER:
            raise ValueError("this is not the player's home")
        self.ask[k], self.listed[k] = max(int(ask if ask is not None else self.home_price()[k] * np.exp(self.p.markup)), 1), 0

    def _player_sold(self, k, price, debt, received):
        self.injected -= received
        if self.owner[k] != PLAYER:                    # the bank sold a home it had taken
            self.ledger.entry(f"home {k}: left after the loan", {"cash": received, "loan_loss": -received})
            return
        self.ledger.entry(f"home {k} sold", {"cash": received, "homes": -price, "home_loans": debt})

    def _pay_homes(self):
        super()._pay_homes()
        if not self.joined:
            return
        if self.player_rent:
            self.injected -= self.player_rent
            self._receive("rent", self.player_rent)
        books, cash = self.accounts, self.ledger.balances
        for k in self.homes_held():
            debt = int(books.mortgages[k])
            if not debt:
                continue
            interest = int(np.ceil(debt * self.mortgage_rate / 12))
            full = min(int(np.ceil(payment(float(debt), self.mortgage_rate, self.months_left[k]))), debt + interest)
            from_cash = min(full, cash["cash"])
            # GAMEPLAY: what the player cannot pay because of real bills is put off without interest and joins the money
            # owed. The limit is the cash the player would now have if no real bill had ever arrived.
            put_off = min(full - from_cash, max(cash["cash"] - self.ledger.owed + self._bills() - from_cash, 0)) if from_cash < full else 0
            paid = from_cash + put_off
            m = np.zeros_like(books.mortgages)
            m[k] = interest - paid                    # unpaid interest is added to the loan
            books.due = interest * (np.arange(books.count) == books.of_home[k])
            books.home("player home loan", 0, 0, m, interest, paid)
            self.injected += paid
            self.ledger.entry(f"home loan {k}", {"cash": -from_cash, "sync_owed": -put_off, "home_loans": paid - interest, "interest": interest})
            self.months_left[k] = max(self.months_left[k] - 1, 1)
            self.missed[k] = 0 if paid >= full else self.missed[k] + 1
            if self.missed[k] >= self.p.patience:
                self._lose_home(k)

    def _lose_home(self, k):
        """The bank takes the home, as it does from everyone after a year of missed payments."""
        debt, value = int(self.accounts.mortgages[k]), int(self.home_price()[k])
        self.former[k], self.owner[k] = PLAYER, NOBODY
        if self.tenant[k] >= 0:
            self.home[self.tenant[k]] = NOBODY
            self._end_lease(k)
        self._list(k, -np.log(1 - self.p.forced_discount))
        self.rent_ask[k] = 0
        self.taken += 1
        self.ledger.entry(f"home {k} taken", {"homes": -value, "home_loans": debt, "loan_loss": value - debt})

    # --- the month ------------------------------------------------------------------
    def _receive(self, source, amount):
        self.ledger.entry(source, {"cash": amount, source: -amount})

    def assets(self):
        """Market value of shares and homes, before loans."""
        shares = int(np.rint(self.books.player @ self.share_price()))
        homes = int(sum(int(v) for v in self.home_price()[self.homes_held()]))
        return shares, homes

    def player_worth(self):
        b = self.ledger.balances
        return b["cash"] + b["shares"] + b["homes"] + b["home_loans"] + b["sync_owed"]

    def _result(self):
        """Everything earned on assets so far: rent, dividends and price changes less trading costs.
        Loan costs are shown on their own."""
        b = self.ledger.balances
        return -(b["gains"] + b["dividends"] + b["rent"] + b["costs"])

    def _market_month(self):
        """One month, and the return of all listed companies together: price changes, dividends and failures."""
        price, on = self.share_price() if self.open else None, self.listed_companies()
        super().step()
        self.age += 1
        if price is None:
            return
        broke = self.monthly[-1][0] == -1
        end = np.where(broke, 0, self.share_price() + self.dividend[:self.shops] / self.p.shares)
        self.market *= float(end[on].sum() / price[on].sum())
        self.age[broke] = 0

    def _recycle(self):
        """ADAPTED: the state borrows the player's idle money and pays it out equally to all households, or takes back what
        the player has added, in proportion to deposits. Without this, rent and dividends paid to a player who never
        spends them drain the economy of money until nobody can sell anything."""
        p, books = self.p, self.accounts
        gap = -self.injected - self.returned              # money missing from the economy because of the player
        if not p.recycle_months or not gap:
            return
        each = int(gap / p.recycle_months)
        if each > 0:
            change = split(each, np.ones(p.households))
        else:
            change = -split(min(-each, int(books.households.sum()) // 10), books.households)
        books.post("player money in circulation", change, issued=int(change.sum()))
        self.returned += int(change.sum())

    def step(self):
        if not self.joined:
            return self._market_month()
        p, books = self.p, self.books
        start = self.ledger.balances["shares"] + self.ledger.balances["homes"] + self.bought
        self._recycle()
        before, market = getattr(self, "result_before", 0), self.market
        self._market_month()
        shares, homes = self.assets()
        gone = {"shares": shares - self.ledger.balances["shares"], "homes": homes - self.ledger.balances["homes"]}
        if any(gone.values()):
            self.ledger.entry(f"month {self.month}: prices", gone | {"gains": -sum(gone.values())})
        self.result_before = self._result()
        self.monthly_score.append((self.result_before - before) / start if start > 0 else 0.0)
        self.monthly_market.append(self.market / market - 1)
        for f in [f for f in self.businesses if books.player[f] <= p.control * p.shares]:      # it failed
            del self.businesses[f]
        self.bought = 0
        for end, restore in [x for x in self.scenarios if x[0] <= self.month]:
            restore()
        self.scenarios = [x for x in self.scenarios if x[0] > self.month]
        self.check_player()

    def check_player(self, valued=True):
        """The player's ledger, the economy's books and the money that crossed between them must agree exactly.

        Between month ends a new purchase stands at what was paid, so its market value is checked at the month end only."""
        b, sent = self.ledger.balances, -self.ledger.balances["real_world"]
        ok = (sum(b.values()) == 0 and b["cash"] >= 0 and b["sync_owed"] <= 0 and not (b["cash"] and b["sync_owed"])
              and b["cash"] + b["sync_owed"] == sent - self.injected - self.share_money
              and -b["home_loans"] == int(self.accounts.mortgages[self.homes_held()].sum())
              and (not valued or (b["shares"], b["homes"]) == self.assets()))
        if not ok:
            raise ArithmeticError("the player's ledger does not match the economy")

    # --- scenarios ------------------------------------------------------------------
    SCENARIOS = ("dearer money", "supply loss", "bank loss", "wary investors", "money handed out", "faster ideas")

    def scenario(self, name, size=None, months=24):
        """Change one cause. Prices, jobs and output then follow from everyone's decisions. All sizes are hypothetical."""
        p, books = self.p, self.accounts
        if name == "dearer money":                       # the central bank raises its rate, then follows its rule again
            self.policy += 0.02 if size is None else size
        elif name == "supply loss":                      # every worker makes less for a while
            left, old = 1 - (0.1 if size is None else size), self.start_output
            self.start_output = old * left
            self.scenarios.append((self.month + months, lambda: setattr(self, "start_output", self.start_output / left)))
        elif name == "bank loss":                        # the largest bank loses its capital and part of its assets
            j = int(books.outside_assets().argmax())
            loss = int(max(books.by[j], 0) + (0.1 if size is None else size) * books.outside_assets()[j])
            books.due = -loss * (np.arange(books.count) == j)
            books.post("scenario loss", issued=-loss, equity=-loss)
        elif name == "wary investors":                   # investors ask for a higher return on shares
            self._for_a_while(months, premium=p.premium + (0.02 if size is None else size))
        elif name == "money handed out":
            gift = np.full(p.households, int((0.1 if size is None else size) * books.households.sum()) // p.households, np.int64)
            books.post("scenario gift", gift, issued=int(gift.sum()))
        elif name == "faster ideas":                     # UNVALIDATED as a picture of a real breakthrough
            self._for_a_while(months, find_chance=p.find_chance * (3 if size is None else size))
        else:
            raise ValueError(f"unknown scenario: {name}")

    def _for_a_while(self, months, **new):
        old = {k: getattr(self.p, k) for k in new}
        self.p = replace(self.p, **new)
        self.scenarios.append((self.month + months, lambda: setattr(self, "p", replace(self.p, **old))))
