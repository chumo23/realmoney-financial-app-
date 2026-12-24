"""Read-only questions about the records. Spending is net of refunds and counted in the purchase's month."""

from typing import Any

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
        f"SELECT * {source} ORDER BY report_date DESC, COALESCE(refund_of, entry_id), kind = 'refund', date "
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
