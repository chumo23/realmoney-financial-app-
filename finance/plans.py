"""Planned payments and savings goals. They only remind and measure: nothing here changes a balance."""

import calendar
import uuid
from collections.abc import Iterator
from datetime import date, timedelta
from itertools import count, takewhile
from typing import Any, Literal

from finance import changes, ledger
from finance.errors import UserError

AHEAD = timedelta(days=60)  # how far ahead payments are listed
PLAN_FIELDS, GOAL_FIELDS = changes.FIELDS["plan"], changes.FIELDS["goal"]


def _day(text: str) -> date:
    try:
        when = date.fromisoformat(text)
    except ValueError:
        raise UserError("Enter a valid date.") from None
    if not 1950 <= when.year <= 2200:
        raise UserError("Enter a valid date.")
    return when


def due_dates(plan: dict[str, Any]) -> Iterator[date]:
    """Every due date in order. A plan for the 31st falls on the last day of shorter months."""
    first, step = date.fromisoformat(plan["first"]), plan["step"]
    last = date.fromisoformat(plan["last"]) if plan["last"] else date(2200, 12, 31)
    n = 0
    while True:
        if plan["unit"] == "week":
            when = first + timedelta(weeks=step * n)
        else:
            months = first.month - 1 + step * n * (12 if plan["unit"] == "year" else 1)
            year, month = first.year + months // 12, months % 12 + 1
            when = date(year, month, min(first.day, calendar.monthrange(year, month)[1]))
        if when > last:
            return
        yield when
        if plan["unit"] == "once":
            return
        n += 1


def entry_ids(plan_id: str, due: str) -> Iterator[str]:
    """The entry for one due date has a fixed ID, so recording it on two devices gives one entry.

    A deleted entry's ID cannot be used again, so recording once more takes the next ID in line.
    """
    for n in count():
        yield str(uuid.uuid5(uuid.UUID(plan_id), f"{due}/{n}" if n else due))


class Dealt:
    """Which due dates were recorded or skipped. One whose entry was deleted is due again."""

    def __init__(self, con: Any):
        self.skips = {(r["plan_id"], r["due"]) for r in con.execute("SELECT plan_id, due FROM current_skip")}
        self.known = {r["entry_id"] for r in con.execute("SELECT DISTINCT entry_id FROM entry_version")}
        self.current = {r["entry_id"] for r in con.execute("SELECT entry_id FROM current_entry")}

    def recorded(self, plan_id: str, due: str) -> bool:
        used = takewhile(self.known.__contains__, entry_ids(plan_id, due))
        return any(entry_id in self.current for entry_id in used)

    def __call__(self, plan_id: str, due: str) -> bool:
        return (plan_id, due) in self.skips or self.recorded(plan_id, due)

    def next(self, plan: dict[str, Any]) -> str | None:
        dates = (d.isoformat() for d in due_dates(plan))
        return next((d for d in dates if not self(plan["plan_id"], d)), None)


type Table = Literal["plan", "goal"]


def _find(con: Any, table: Table, key: str, version: int | None = None) -> dict[str, Any]:
    row = con.execute(f"SELECT * FROM current_{table} WHERE {table}_id = ?", (key,)).fetchone()  # nosec B608
    if row is None:
        raise UserError("That item no longer exists.", 404)
    if version is not None and row["version"] != version:
        raise UserError("That was changed in another window. Reload and try again.", 409)
    return dict(row)


def _record(con: Any, table: str, keys: dict[str, str], row: dict[str, Any], deleted: bool = False) -> None:
    at = changes.now()
    put(con, table, keys, row, deleted, at)
    changes.write(con, table, "|".join(keys.values()), changes.outward(con, row), deleted, at)


def put(con: Any, table: str, keys: dict[str, str], row: dict[str, Any], deleted: bool, at: str) -> None:
    """Add the next version. Earlier ones are never changed."""
    same = " AND ".join(f"{k} = ?" for k in keys)
    newest = con.execute(f"SELECT MAX(version) FROM {table}_version WHERE {same}", tuple(keys.values()))  # nosec B608
    row = {
        **keys,
        "version": (newest.fetchone()[0] or 0) + 1,
        "deleted": int(deleted),
        "recorded_at": at,
        **row,
    }
    con.execute(
        f"INSERT INTO {table}_version ({', '.join(row)}) VALUES ({', '.join('?' * len(row))})",  # nosec B608
        tuple(row.values()),
    )


def _exists(con: Any, table: Table, key: str) -> bool:
    found = con.execute(f"SELECT 1 FROM {table}_version WHERE {table}_id = ?", (key,))  # nosec B608
    return found.fetchone() is not None


def save_plan(con: Any, key: str, version: int, data: dict[str, Any], today: date) -> None:
    old = _find(con, "plan", key, version) if version else None
    if old is None and _exists(con, "plan", key):  # the same form was sent twice
        return
    first = _day(data["next"])
    last = _day(data["last"]) if data["last"] and data["unit"] != "once" else None
    if last and last < first:
        raise UserError("The end date cannot be before the next due date.")
    plan = {f: data.get(f) for f in PLAN_FIELDS}
    plan |= {"first": first.isoformat(), "last": last and last.isoformat()}
    if plan["unit"] == "once":
        plan["step"] = 1
    # The same rules as a real entry, as if it were recorded today.
    same = {f: plan[f] for f in ledger.FIELDS if f in plan}
    checked = ledger.validate(
        con, {**same, "entry_id": key, "date": today.isoformat(), "refund_of": None, "note": ""}, old, today
    )
    plan |= {f: checked[f] for f in same}
    kept = old and (old["unit"], old["step"]) == (plan["unit"], plan["step"])
    if old and kept and Dealt(con).next(old) == plan["first"]:
        plan["first"] = old["first"]  # the schedule did not change, so the 31st stays the 31st
    elif first < today - timedelta(days=366):
        raise UserError("Choose a due date within the last year, or later.")
    _record(con, "plan", {"plan_id": key}, plan)


def _check_due(con: Any, key: str, due: str) -> str:
    when = _day(due)
    if when not in until(_find(con, "plan", key), when):
        raise UserError("That payment is no longer planned. Reload and try again.", 409)
    return when.isoformat()


def record(con: Any, key: str, due: str, data: dict[str, Any], today: date) -> str:
    """Turn one due date into a real entry. The person asks for each one; nothing is recorded by itself."""
    due = _check_due(con, key, due)
    if (key, due) in Dealt(con).skips:
        raise UserError("That payment was skipped. Bring it back first.", 409)
    for entry_id in entry_ids(key, due):
        entry = ledger.current(con, entry_id)
        if entry:
            sent = ledger.validate(con, {**ledger.BLANK, **data, "entry_id": entry_id}, entry, today)
            if all(sent[f] == entry[f] for f in ledger.FIELDS):  # the same form was sent twice
                return entry_id
            raise UserError("That payment was already recorded. Reload to see it.", 409)
        if not con.execute("SELECT 1 FROM entry_version WHERE entry_id = ?", (entry_id,)).fetchone():
            return ledger.add(con, data, today, entry_id)
    raise AssertionError  # the IDs never run out


def skip(con: Any, key: str, due: str) -> None:
    due = _check_due(con, key, due)
    dealt = Dealt(con)
    if dealt.recorded(key, due):
        raise UserError("That payment was already recorded. Reload to see it.", 409)
    if (key, due) not in dealt.skips:
        _record(con, "skip", {"plan_id": key, "due": due}, {})


def unskip(con: Any, key: str, due: str) -> None:
    if (key, due) in Dealt(con).skips:
        _record(con, "skip", {"plan_id": key, "due": due}, {}, deleted=True)


def remove(con: Any, table: Table, key: str, version: int) -> None:
    """Entries already recorded from a plan stay."""
    old = _find(con, table, key, version)
    fields = PLAN_FIELDS if table == "plan" else GOAL_FIELDS
    _record(con, table, {f"{table}_id": key}, {f: old[f] for f in fields}, deleted=True)


def save_goal(con: Any, key: str, version: int, data: dict[str, Any], today: date) -> None:
    old = _find(con, "goal", key, version) if version else None
    if old is None and _exists(con, "goal", key):
        return
    account = con.execute("SELECT * FROM account WHERE id = ?", (data["account_id"],)).fetchone()
    if account is None or account["type"] in ("card", "loan"):
        raise UserError("Choose the account that holds the savings.")
    if account["archived"] and not (old and old["account_id"] == account["id"]):
        raise UserError("That account is closed. Choose another one.")
    by_date = _day(data["by_date"]).isoformat() if data["by_date"] else None
    if by_date and by_date <= today.isoformat() and not (old and old["by_date"] == by_date):
        raise UserError("Choose a date after today.")
    finished = ((old and old["finished_on"]) or today.isoformat()) if data["finished"] else None
    goal = {f: data.get(f) for f in GOAL_FIELDS} | {"by_date": by_date, "finished_on": finished}
    _record(con, "goal", {"goal_id": key}, goal)


def until(plan: dict[str, Any], end: date) -> Iterator[date]:
    for when in due_dates(plan):
        if when > end:
            return
        yield when


def goals(con: Any, today: date) -> list[dict[str, Any]]:
    """Goals that share an account are filled from its balance one after another, the earliest date first."""
    left = {key: max(sen, 0) for key, sen in ledger.balances(con).items()}
    result = []
    for row in con.execute(
        "SELECT g.*, (SELECT MIN(c.recorded_at) FROM change c WHERE c.kind = 'goal' AND c.item = g.goal_id) AS began "
        "FROM current_goal g ORDER BY finished_on IS NOT NULL, by_date IS NULL, by_date, began, goal_id"
    ):
        goal = dict(row)
        goal |= {"saved_sen": 0, "monthly_sen": None}
        if goal["finished_on"] is None:
            goal["saved_sen"] = min(left.get(goal["account_id"], 0), goal["target_sen"])
            left[goal["account_id"]] = left.get(goal["account_id"], 0) - goal["saved_sen"]
            short = goal["target_sen"] - goal["saved_sen"]
            if short and goal["by_date"] and goal["by_date"] > today.isoformat():
                by = date.fromisoformat(goal["by_date"])
                months = max((by.year - today.year) * 12 + by.month - today.month, 1)
                goal["monthly_sen"] = -(-short // months)
        result.append(goal)
    return result


def overview(con: Any, today: date) -> dict[str, Any]:
    dealt = Dealt(con)
    plans: list[dict[str, Any]] = []
    due: list[dict[str, str]] = []
    skipped: list[dict[str, str]] = []
    for row in con.execute("SELECT * FROM current_plan ORDER BY name COLLATE NOCASE, plan_id"):
        plan = dict(row)
        key = plan["plan_id"]
        plans.append({**plan, "next": dealt.next(plan)})
        for when in (d.isoformat() for d in until(plan, today + AHEAD)):
            if (key, when) in dealt.skips:
                if when >= (today - AHEAD).isoformat():
                    skipped.append({"plan_id": key, "due": when})
            elif not dealt.recorded(key, when):
                due.append({"plan_id": key, "due": when})
    due.sort(key=lambda d: d["due"])
    skipped.sort(key=lambda d: d["due"])
    return {"plans": plans, "due": due, "skipped": skipped, "goals": goals(con, today)}
