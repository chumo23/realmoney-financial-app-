"""Virtual ledger fed by copies of real events. Amounts are whole sen.

The real side is only ever read. This module has no way to write to it.
"""

from collections import defaultdict
from dataclasses import dataclass

NO_EFFECT = {
    "transfer", "loan_received", "loan_principal", "asset_purchase", "asset_sale", "card_payment",
}
OUTFLOW = {"expense", "loan_interest", "fee"}


@dataclass(frozen=True)
class RealEvent:
    event_id: str
    version: int
    kind: str
    amount: int = 0
    refund_of: str | None = None
    settled: bool = True


class VirtualLedger:
    """Accounts: cash, sync_owed (negative when owed), real_world and named virtual accounts."""

    def __init__(self):
        self.entries = []
        self.applied = {}
        self.balances = defaultdict(int)

    def _post(self, reference, lines):
        if sum(lines.values()) != 0:
            raise ValueError("entry does not balance")
        self.entries.append((reference, dict(lines)))
        for account, amount in lines.items():
            self.balances[account] += amount

    def _move_cash(self, reference, change):
        """Apply a real-world change. Shortfalls become an amount owed, never a forced sale."""
        cash, owed = self.balances["cash"], -self.balances["sync_owed"]
        net = cash - owed + change
        new_cash, new_owed = max(net, 0), max(-net, 0)
        self._post(reference, {
            "cash": new_cash - cash, "sync_owed": owed - new_owed, "real_world": -change,
        })

    def _refunded(self, event_id, ignore):
        return sum(e.amount for i, (e, _) in self.applied.items()
                   if e.refund_of == event_id and i != ignore)

    def _effect(self, event):
        if event.amount < 0:
            raise ValueError("amounts must not be negative")
        if event.kind in NO_EFFECT or event.kind == "deleted":
            return 0
        if event.kind == "income":
            return event.amount
        if event.kind in OUTFLOW:
            return -event.amount
        if event.kind == "refund":
            original = self.applied.get(event.refund_of)
            if original is None or original[0].kind not in OUTFLOW:
                raise ValueError("refund must refer to a recorded expense")
            if event.amount + self._refunded(event.refund_of, event.event_id) > original[0].amount:
                raise ValueError("refunds exceed the original expense")
            return event.amount
        raise ValueError(f"unknown event kind: {event.kind}")

    def sync(self, event):
        """Apply a real event once. A higher version replaces the earlier one."""
        if not event.settled:
            return False
        previous = self.applied.get(event.event_id)
        if previous and previous[0].version >= event.version:
            return False
        refunded = self._refunded(event.event_id, None)
        if refunded and (event.kind not in OUTFLOW or event.amount < refunded):
            raise ValueError("correct the refund before reducing the expense it refers to")
        effect = self._effect(event)
        if previous and previous[1]:
            self._move_cash(f"{event.event_id} v{previous[0].version} reversed", -previous[1])
        if effect:
            self._move_cash(f"{event.event_id} v{event.version}", effect)
        self.applied[event.event_id] = (event, effect)
        return True

    def buy(self, reference, account, value, cost=0):
        if value <= 0 or cost < 0:
            raise ValueError("invalid amounts")
        if self.balances["sync_owed"] < 0:
            raise ValueError("clear the sync balance before new virtual purchases")
        if value + cost > self.balances["cash"]:
            raise ValueError("not enough virtual cash")
        self._post(reference, {"cash": -(value + cost), account: value, "trading_costs": cost})

    def sell(self, reference, account, value, cost=0):
        if value <= 0 or cost < 0 or cost > value:
            raise ValueError("invalid amounts")
        if value > self.balances[account]:
            raise ValueError("cannot sell more than is held")
        self._post(reference, {"cash": value - cost, account: -value, "trading_costs": cost})
        self._move_cash(f"{reference} settle", 0)

    def revalue(self, reference, account, change):
        if self.balances[account] + change < 0:
            raise ValueError("a holding cannot be worth less than zero")
        self._post(reference, {account: change, "gains": -change})

    def balanced(self):
        rebuilt = defaultdict(int)
        for _, lines in self.entries:
            for account, amount in lines.items():
                rebuilt[account] += amount
        same = all(rebuilt[a] == self.balances[a] for a in set(rebuilt) | set(self.balances))
        return sum(self.balances.values()) == 0 and same and self.balances["cash"] >= 0
