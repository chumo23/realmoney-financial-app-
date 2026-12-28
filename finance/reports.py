"""Read-only questions about the records. Spending is net of refunds and counted in the purchase's month."""

from collections import defaultdict
from datetime import date, timedelta
from typing import Any

from finance.ledger import postings

# A refund is reported with its purchase, so it lowers the month the money was spent in.
REPORTED = """
SELECT e.*, COALESCE(o.date, e.date) AS report_date, o.note AS original_note
FROM current_entry e LEFT JOIN current_entry o ON o.entry_id = e.refund_of
"""

SPENT = "CASE kind WHEN 'expense' THEN amount_sen WHEN 'refund' THEN -amount_sen ELSE fee_sen END"
INCOME = "CASE kind WHEN 'income' THEN amount_sen ELSE 0 END"


def entries(
    con: Any, *, start: str = "", end: str = "9999", category: int | None = None, account: int | None = None,
    kind: str | None = None, text: str = "", limit: int = 100, offset: int = 0,
) -> dict[str, Any]:
    where = ["report_date >= ?", "report_date <= ?"]
    values: list[Any] = [start, end]
    if category is not None:
        where.append("category_id = ?")
        values.append(category)
    if account is not None:
        where.append("? IN (account_id, to_account_id)")
        values.append(account)
    if kind:
        where.append("kind = ?")
        values.append(kind)
    if text:
        where.append("instr(lower(note || ' ' || COALESCE(original_note, '')), lower(?)) > 0")
        values.append(text)
    # The conditions are fixed text. Everything typed by the person is passed as a value.
    source = f"FROM ({REPORTED}) WHERE {' AND '.join(where)}"  # nosec B608
    total = con.execute(
        f"SELECT COUNT(*) AS count, COALESCE(SUM({INCOME}), 0) AS income_sen, "
        f"COALESCE(SUM({SPENT}), 0) AS spent_sen {source}", values
    ).fetchone()
    rows = con.execute(
        f"SELECT * {source} ORDER BY report_date DESC, COALESCE(refund_of, entry_id), kind = 'refund', date, entry_id "
        "LIMIT ? OFFSET ?", [*values, limit, offset]
    )
    return {**dict(total), "entries": [dict(r) for r in rows]}


def months(con: Any, year: int) -> list[dict[str, Any]]:
    rows = con.execute(
        f"SELECT substr(report_date, 1, 7) AS month, SUM({INCOME}) AS income_sen, SUM({SPENT}) AS spent_sen "  # nosec B608
        f"FROM ({REPORTED}) WHERE substr(report_date, 1, 4) = ? GROUP BY month", (f"{year:04}",)
    )
    found = {r["month"]: dict(r) for r in rows}
    names = [f"{year:04}-{m:02}" for m in range(1, 13)]
    return [found.get(m, {"month": m, "income_sen": 0, "spent_sen": 0}) for m in names]


def budgets(con: Any, month: str) -> list[dict[str, Any]]:
    """Every visible or used expense category, with its limit in force and what was spent."""
    spent = {
        r["category_id"]: r["sen"]
        for r in con.execute(
            f"SELECT category_id, SUM({SPENT}) AS sen FROM ({REPORTED}) "  # nosec B608
            "WHERE substr(report_date, 1, 7) = ? AND kind <> 'income' AND category_id IS NOT NULL "
            "GROUP BY category_id", (month,)
        )
    }
    rows = con.execute(
        "SELECT c.id, c.name, c.archived, (SELECT b.limit_sen FROM budget b WHERE b.category_id = c.id "
        "AND b.month <= ? ORDER BY b.month DESC LIMIT 1) AS limit_sen "
        "FROM category c WHERE c.kind = 'expense' ORDER BY c.id", (month,)
    )
    result = [{**dict(r), "spent_sen": spent.get(r["id"], 0)} for r in rows]
    return [r for r in result if not r["archived"] or r["spent_sen"]]


def statement(con: Any, month: str) -> dict[str, Any]:
    """Income, spending and net for a month, tied to how the account balances changed.

    Change in all accounts = net + starting balances + adjustments + refund timing. The last item exists
    because a refund lowers its purchase's month, while the money may arrive in another month.
    """
    names = {r["id"]: r["name"] for r in con.execute("SELECT id, name FROM category")}
    lines: dict[str, dict[int, int]] = {"income": defaultdict(int), "spending": defaultdict(int)}
    start: dict[int, int] = defaultdict(int)
    change: dict[int, int] = defaultdict(int)
    other = {"opening": 0, "adjustment": 0, "refund_timing": 0}
    for row in con.execute(REPORTED):
        entry = dict(row)
        arrived, reported = entry["date"][:7], entry["report_date"][:7]
        if arrived <= month:
            for (column, target), sen in postings(entry).items():
                if column == "account_id":
                    (change if arrived == month else start)[target] += sen
        if entry["kind"] in ("opening", "adjustment") and arrived == month:
            other[entry["kind"]] += entry["amount_sen"]
        if entry["kind"] == "refund":
            other["refund_timing"] += entry["amount_sen"] * ((arrived == month) - (reported == month))
        if reported == month:
            if entry["kind"] == "income":
                lines["income"][entry["category_id"]] += entry["amount_sen"]
            elif entry["kind"] == "expense":
                lines["spending"][entry["category_id"]] += entry["amount_sen"]
            elif entry["kind"] == "refund":
                lines["spending"][entry["category_id"]] -= entry["amount_sen"]
            elif entry["fee_sen"]:
                lines["spending"][entry["category_id"]] += entry["fee_sen"]
    income, spending = (sum(lines[side].values()) for side in ("income", "spending"))
    return {
        "month": month,
        **{
            side: [
                {"name": names[key], "sen": sen}
                for key, sen in sorted(found.items(), key=lambda item: (-item[1], names[item[0]], item[0]))
            ]
            for side, found in lines.items()
        },
        "income_sen": income,
        "spent_sen": spending,
        "net_sen": income - spending,
        "accounts": [
            {"id": r["id"], "name": r["name"], "start_sen": start[r["id"]],
             "end_sen": start[r["id"]] + change[r["id"]]}
            for r in con.execute("SELECT id, name FROM account ORDER BY id")
            if start[r["id"]] or change[r["id"]]
        ],
        "change_sen": sum(change.values()),
        **{f"{name}_sen": sen for name, sen in other.items()},
    }


def trends(con: Any, today: date) -> dict[str, Any]:
    """Each account's balance at the end of every day since three months before this one, and this month's spending."""
    month = today.isoformat()[:7]
    first = today.replace(day=1)
    for _ in range(3):
        first = (first - timedelta(days=1)).replace(day=1)
    opened = con.execute("SELECT MIN(date) FROM current_entry WHERE kind = 'opening'").fetchone()[0]
    first = min(max(first, date.fromisoformat(opened)), today) if opened else today
    before: dict[int, int] = defaultdict(int)
    moves: dict[tuple[int, str], int] = defaultdict(int)
    spent: dict[str, int] = defaultdict(int)
    for row in con.execute(REPORTED):
        entry = dict(row)
        for (column, target), sen in postings(entry).items():
            if column != "account_id":
                continue
            if entry["date"] < first.isoformat():
                before[target] += sen
            else:
                moves[target, entry["date"]] += sen
        if entry["report_date"][:7] == month:
            spent[entry["report_date"]] += {
                "expense": entry["amount_sen"], "refund": -entry["amount_sen"]
            }.get(entry["kind"], entry["fee_sen"])
    days = [(first + timedelta(days=n)).isoformat() for n in range((today - first).days + 1)]
    balances = {}
    for account in (r["id"] for r in con.execute("SELECT id FROM account ORDER BY id")):
        total, line = before[account], []
        for day in days:
            total += moves[account, day]
            line.append(total)
        balances[account] = line
    return {"first": days[0], "balances": balances, "spent": {day: sen for day, sen in spent.items() if sen}}
