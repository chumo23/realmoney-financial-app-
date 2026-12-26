"""Made-up records for trying and testing the app. Every name and amount here is invented."""

import uuid
from datetime import date, timedelta

from finance import ledger, plans
from finance.store import Store


def fill(store: Store, today: date | None = None) -> None:
    today = today or date.today()
    first = today.replace(day=1)
    start = (first - timedelta(days=80)).replace(day=1)
    with store.write() as con:
        def account(name: str, kind: str, opening: int) -> int:
            key = con.execute("INSERT INTO account (name, type) VALUES (?, ?)", (name, kind)).lastrowid
            ledger.add(con, {"kind": "opening", "date": start.isoformat(), "amount_sen": opening,
                             "account_id": key}, today)
            return key

        bank = account("Bank A", "bank", 250_000)
        wallet = account("E-wallet", "ewallet", 5_000)
        cash = account("Cash", "cash", 12_000)
        card = account("Card B", "card", -20_000)
        loan = account("Study loan", "loan", -1_200_000)
        savings = account("Savings", "savings", 300_000)
        category = {(r["kind"], r["name"]): r["id"] for r in con.execute("SELECT * FROM category")}
        for name, limit in (("Food", 60_000), ("Transport", 25_000), ("Utilities", 24_000)):
            con.execute("INSERT INTO budget VALUES (?, ?, ?)",
                        (category["expense", name], start.isoformat()[:7], limit))

        def add(when: date, kind: str, sen: int, source: int, note: str = "", name: str = "", **more) -> str | None:
            if when > today:
                return None
            side = "income" if kind == "income" else "expense"
            return ledger.add(con, {"kind": kind, "date": when.isoformat(), "amount_sen": sen, "account_id": source,
                                    "category_id": category.get((side, name)), "note": note, **more}, today)

        month = start
        while month <= first:
            def day(n: int, month: date = month) -> date:
                return month.replace(day=n)

            add(day(1), "income", 380_000, bank, "December pay" if month.month == 12 else "Monthly pay", "Salary")
            add(day(1), "expense", 95_000, bank, "Room rent", "Housing")
            add(day(2), "expense", 6_420, bank, "Weekly shop", "Groceries")
            add(day(2), "transfer", 8_000, bank, "Top up", to_account_id=wallet)
            add(day(2), "transfer", 6_000, bank, "Cash withdrawal", to_account_id=cash)
            add(day(3), "transfer", 35_000, bank, "Instalment", "Loan interest", to_account_id=loan, fee_sen=4_000)
            add(day(4), "expense", 26_000, bank, "Electricity and water", "Utilities")
            add(day(5), "transfer", 30_000, bank, "Put aside", to_account_id=savings)
            shoes = add(day(6), "expense", 18_900, card, "Running shoes", "Shopping")
            if shoes:
                add(day(9), "refund", 4_000, card, "Price match", refund_of=shoes)
            for n, sen in ((3, 1_250), (7, 2_300), (10, 1_890), (14, 3_400), (17, 1_560), (21, 2_750)):
                add(day(n), "expense", sen, wallet if n % 2 else cash, "Lunch", "Food")
            for n in (5, 12, 19):
                add(day(n), "expense", 6_000, card, "Fuel", "Transport")
            add(day(20), "transfer", 20_000, bank, "Card bill", to_account_id=card)
            month = (month.replace(day=28) + timedelta(days=4)).replace(day=1)

        def plan(when: date, kind: str, sen: int, source: int, name: str, group: str = "", unit: str = "month",
                 **more) -> None:
            side = "income" if kind == "income" else "expense"
            plans.save_plan(con, str(uuid.uuid4()), 0, {
                "name": name, "kind": kind, "amount_sen": sen, "account_id": source, "to_account_id": None,
                "category_id": category.get((side, group)), "fee_sen": 0, "unit": unit, "step": 1,
                "next": when.isoformat(), "last": None, **more,
            }, today)

        # `month` is now the first day of next month.
        plan(today - timedelta(days=1), "expense", 4_500, bank, "Phone bill", "Utilities")
        plan(today + timedelta(days=3), "expense", 1_690, card, "Music subscription", "Leisure")
        plan(month, "income", 380_000, bank, "Monthly pay", "Salary")
        plan(month, "expense", 95_000, bank, "Room rent", "Housing")
        plan(month.replace(day=3), "transfer", 35_000, bank, "Study loan instalment", "Loan interest",
             to_account_id=loan, fee_sen=4_000)
        plan(month.replace(day=5), "transfer", 30_000, bank, "Put aside", to_account_id=savings)
        plan(month.replace(day=15), "expense", 42_000, bank, "Car insurance", "Insurance", "year")
        for name, target, days in (("Emergency fund", 600_000, 240), ("New laptop", 350_000, 420)):
            plans.save_goal(con, str(uuid.uuid4()), 0, {
                "name": name, "target_sen": target, "account_id": savings, "finished": False,
                "by_date": (today + timedelta(days=days)).isoformat(),
            }, today)
