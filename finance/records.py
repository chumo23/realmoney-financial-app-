"""Accounts, categories and budget limits. They hold the latest state; the list of changes holds the past."""

import uuid
from datetime import date
from typing import Any

from finance import changes, ledger
from finance.errors import UserError


def _plain(name: str) -> str:
    """As SQLite compares names: only A to Z ignore case."""
    return "".join(c.lower() if c.isascii() else c for c in name)


def _refuse_used(con: Any, table: str, name: str, key: int, kind: str = "") -> None:
    sql = f"SELECT 1 FROM {table} WHERE name = ? AND id <> ?" + (" AND kind = ?" if kind else "")  # nosec B608
    if con.execute(sql, (name, key, kind) if kind else (name, key)).fetchone():
        raise UserError("That name is already used.")


def _find(con: Any, table: str, key: int) -> dict[str, Any]:
    row = con.execute(f"SELECT * FROM {table} WHERE id = ?", (key,)).fetchone()  # nosec B608
    if row is None:
        raise UserError("That item no longer exists.", 404)
    return dict(row)


def add_account(con: Any, name: str, kind: str, opening_sen: int, when: str, today: date) -> int:
    _refuse_used(con, "account", name, 0)
    uid = str(uuid.uuid4())
    key = con.execute("INSERT INTO account (uid, name, type) VALUES (?, ?, ?)", (uid, name, kind)).lastrowid
    changes.write(con, "account", uid, {"name": name, "type": kind, "archived": 0})
    ledger.add(con, {"kind": "opening", "date": when, "amount_sen": opening_sen, "account_id": key}, today)
    return key


def add_category(con: Any, name: str, kind: str) -> int:
    _refuse_used(con, "category", name, 0, kind)
    uid = str(uuid.uuid4())
    key = con.execute("INSERT INTO category (uid, name, kind) VALUES (?, ?, ?)", (uid, name, kind)).lastrowid
    changes.write(con, "category", uid, {"name": name, "kind": kind, "archived": 0})
    return key


def change(con: Any, table: str, key: int, name: str, archived: bool) -> None:
    """Rename, hide or show an account or a category."""
    old = _find(con, table, key)
    new = {**old, "name": name, "archived": int(archived)}
    if new == old:
        return
    if table == "account":
        if archived and ledger.balances(con).get(key, 0):
            raise UserError("Bring the balance to zero before closing this account.")
        _refuse_used(con, table, name, key)
    else:
        _refuse_used(con, table, name, key, old["kind"])
    con.execute(f"UPDATE {table} SET name = ?, archived = ? WHERE id = ?", (name, int(archived), key))  # nosec B608
    changes.write(con, table, old["uid"], new)
    settle_names(con, table)


def set_limit(con: Any, category_id: int, month: str, limit_sen: int | None) -> None:
    found = con.execute("SELECT uid, kind FROM category WHERE id = ?", (category_id,)).fetchone()
    if found is None or found["kind"] != "expense":
        raise UserError("Budgets are for expense categories.")
    put_limit(con, category_id, month, limit_sen)
    changes.write(con, "budget", f"{found['uid']}|{month}", {"limit_sen": limit_sen})


def put_limit(con: Any, category_id: int, month: str, limit_sen: int | None) -> None:
    con.execute(
        "INSERT INTO budget VALUES (?, ?, ?) ON CONFLICT DO UPDATE SET limit_sen = excluded.limit_sen",
        (category_id, month, limit_sen),
    )


def names(con: Any, table: str) -> dict[str, str]:
    """What each item is called here. Two devices can use one name for two items, so the later gets a number."""
    items = {}
    for (item,) in con.execute("SELECT DISTINCT item FROM change WHERE kind = ?", (table,)).fetchall():
        past = changes.of_item(con, table, item)
        data = changes.newest(past)[0].data
        items[item] = (min(c.recorded_at for c in past), item, data["name"], data.get("kind", ""))
    wanted = {(kind, _plain(name)) for _, _, name, kind in items.values()}
    used: set[tuple[str, str]] = set()
    result = {}
    for _, item, name, kind in sorted(items.values()):
        shown, n = name, 2
        if (kind, _plain(name)) in used:
            while (kind, _plain(shown := f"{name} ({n})")) in wanted | used:
                n += 1
        used.add((kind, _plain(shown)))
        result[item] = shown
    return result


def settle_names(con: Any, table: str) -> None:
    now = {r["uid"]: r["name"] for r in con.execute(f"SELECT uid, name FROM {table}")}  # nosec B608
    moved = {uid: name for uid, name in names(con, table).items() if now[uid] != name}
    for uid in moved:  # out of the way first, so two items can swap names
        con.execute(f"UPDATE {table} SET name = uid WHERE uid = ?", (uid,))  # nosec B608
    for uid, name in moved.items():
        con.execute(f"UPDATE {table} SET name = ? WHERE uid = ?", (name, uid))  # nosec B608
