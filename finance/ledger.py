"""Posting rules. Every version of an entry is backed by postings that sum to zero, in whole sen."""

import uuid
from collections import defaultdict
from datetime import date
from typing import Any

from finance import changes
from finance.errors import UserError

MAX_SEN = 10**12
FIELDS = (
    "kind", "date", "amount_sen", "account_id", "to_account_id", "category_id", "fee_sen", "refund_of", "note",
)
BLANK = {"to_account_id": None, "category_id": None, "fee_sen": 0, "refund_of": None, "note": ""}

type Target = tuple[str, Any]


def postings(e: dict[str, Any]) -> dict[Target, int]:
    """Accounts hold what you have (negative when owed). Categories and equity take the other side."""
    account: Target = ("account_id", e["account_id"])
    category: Target = ("category_id", e["category_id"])
    amount, fee = e["amount_sen"], e["fee_sen"]
    match e["kind"]:
        case "income" | "refund":
            lines = {account: amount, category: -amount}
        case "expense":
            lines = {account: -amount, category: amount}
        case "transfer":
            lines = {account: -amount, ("account_id", e["to_account_id"]): amount - fee, category: fee}
        case "opening" | "adjustment":
            lines = {account: amount, ("equity", e["kind"]): -amount}
        case _:
            raise ValueError("unknown kind")
    if sum(lines.values()) != 0:
        raise ValueError("entry does not balance")
    return {target: sen for target, sen in lines.items() if sen}


def current(con: Any, entry_id: str) -> dict[str, Any] | None:
    row = con.execute("SELECT * FROM current_entry WHERE entry_id = ?", (entry_id,)).fetchone()
    return dict(row) if row else None


def refunds_of(con: Any, entry_id: str) -> list[dict[str, Any]]:
    rows = con.execute("SELECT * FROM current_entry WHERE refund_of = ? ORDER BY date", (entry_id,))
    return [dict(r) for r in rows]


def _post(con: Any, entry: dict[str, Any], role: str, version: int) -> None:
    journal = con.execute(
        "INSERT INTO journal (entry_id, version, role) VALUES (?, ?, ?)", (entry["entry_id"], version, role)
    ).lastrowid
    sign = -1 if role == "reverse" else 1
    for (column, target), sen in postings(entry).items():
        con.execute(
            f"INSERT INTO posting (journal_id, {column}, amount_sen) VALUES (?, ?, ?)",  # nosec B608
            (journal, target, sign * sen),
        )


def _record(con: Any, entry: dict[str, Any], deleted: bool = False) -> None:
    at = changes.now()
    put(con, entry, deleted, at)
    changes.write(con, "entry", entry["entry_id"], changes.outward(con, entry), deleted, at)


def put(con: Any, entry: dict[str, Any], deleted: bool, at: str) -> None:
    """Add the next version and its postings. Earlier ones are never changed."""
    old = current(con, entry["entry_id"])
    newest = con.execute("SELECT MAX(version) FROM entry_version WHERE entry_id = ?", (entry["entry_id"],))
    version = (newest.fetchone()[0] or 0) + 1
    con.execute(
        "INSERT INTO entry_version (entry_id, version, deleted, recorded_at, kind, date, amount_sen, "
        "account_id, to_account_id, category_id, fee_sen, refund_of, note) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (entry["entry_id"], version, int(deleted), at, *(entry[f] for f in FIELDS)),
    )
    if old:
        _post(con, old, "reverse", version)
    if not deleted:
        _post(con, entry, "post", version)


def _account(con: Any, account_id: int | None, keep: tuple[int | None, ...]) -> Any:
    row = con.execute("SELECT * FROM account WHERE id = ?", (account_id,)).fetchone()
    if row is None:
        raise UserError("Choose an account.")
    if row["archived"] and account_id not in keep:
        raise UserError("That account is closed. Choose another one.")
    return row


def _check_category(con: Any, category_id: int | None, kind: str, keep: int | None) -> None:
    row = con.execute("SELECT * FROM category WHERE id = ?", (category_id,)).fetchone()
    if row is None or row["kind"] != kind:
        raise UserError("Choose a category.")
    if row["archived"] and category_id != keep:
        raise UserError("That category is hidden. Choose another one.")


def validate(con: Any, e: dict[str, Any], old: dict[str, Any] | None, today: date) -> dict[str, Any]:
    kind, amount = e["kind"], e["amount_sen"]
    signed = kind in ("opening", "adjustment")
    if type(amount) is not int or type(e["fee_sen"]) is not int:
        raise UserError("Amounts must be whole sen.")
    if not signed and amount <= 0:
        raise UserError("Enter an amount above zero.")
    if abs(amount) > MAX_SEN:
        raise UserError("That amount is too large.")
    try:
        when = date.fromisoformat(e["date"])
    except ValueError:
        raise UserError("Enter a valid date.") from None
    if when > today:
        raise UserError("Choose today or an earlier date.")
    if when.year < 1950:
        raise UserError("Enter a date from 1950 onwards.")
    e = {**e, "date": when.isoformat(), "note": e["note"].strip()}
    keep = (old["account_id"], old["to_account_id"]) if old else ()
    keep_category = old["category_id"] if old else None
    account = _account(con, e["account_id"], keep)

    if kind != "transfer":
        e |= {"to_account_id": None, "fee_sen": 0}
    if kind != "refund":
        e |= {"refund_of": None}
    if kind in ("income", "expense", "refund") and account["type"] == "loan":
        raise UserError("Use a transfer for money going to or from a loan.")

    if kind in ("income", "expense"):
        _check_category(con, e["category_id"], kind, keep_category)
    elif kind == "transfer":
        _account(con, e["to_account_id"], keep)
        if e["account_id"] == e["to_account_id"]:
            raise UserError("Choose two different accounts.")
        if not 0 <= e["fee_sen"] <= amount:
            raise UserError("Fees or interest cannot be more than the amount paid.")
        if e["fee_sen"]:
            _check_category(con, e["category_id"], "expense", keep_category)
        else:
            e |= {"category_id": None}
    elif kind == "refund":
        original = current(con, e["refund_of"] or "")
        if original is None or original["kind"] != "expense":
            raise UserError("A refund must belong to an expense.")
        if e["date"] < original["date"]:
            raise UserError("A refund cannot be dated before the purchase.")
        others = sum(r["amount_sen"] for r in refunds_of(con, e["refund_of"]) if r["entry_id"] != e["entry_id"])
        if others + amount > original["amount_sen"]:
            raise UserError("Refunds cannot add up to more than the purchase.")
        e |= {"category_id": original["category_id"]}
    else:
        e |= {"category_id": None}
    _check_start(con, e)
    return e


def _check_start(con: Any, e: dict[str, Any]) -> None:
    """An opening balance already contains everything before it, so earlier entries would count twice."""
    if e["kind"] == "opening":
        clash = con.execute(
            "SELECT 1 FROM current_entry WHERE ? IN (account_id, to_account_id) AND entry_id <> ? AND date < ?",
            (e["account_id"], e["entry_id"], e["date"]),
        ).fetchone()
        if clash:
            raise UserError("This account has entries before that date. Choose an earlier starting date.")
        return
    clash = con.execute(
        "SELECT 1 FROM current_entry WHERE kind = 'opening' AND account_id IN (?, ?) AND date > ?",
        (e["account_id"], e["to_account_id"], e["date"]),
    ).fetchone()
    if clash:
        raise UserError(
            "That date is before the account's starting date. Its opening balance already includes it. "
            "Choose a later date, or change the opening balance first."
        )


def add(con: Any, data: dict[str, Any], today: date, entry_id: str | None = None) -> str:
    entry_id = entry_id or str(uuid.uuid4())
    entry = {**BLANK, **data, "entry_id": entry_id}
    existing = con.execute("SELECT 1 FROM entry_version WHERE entry_id = ?", (entry_id,)).fetchone()
    if existing:  # the same form was sent twice
        return entry_id
    _record(con, validate(con, entry, None, today))
    return entry_id


def _current_version(con: Any, entry_id: str, version: int) -> dict[str, Any]:
    old = current(con, entry_id)
    if old is None:
        raise UserError("That entry no longer exists.", 404)
    if old["version"] != version:
        raise UserError("That entry was changed in another window. Reload and try again.", 409)
    return old


def edit(con: Any, entry_id: str, version: int, data: dict[str, Any], today: date) -> None:
    old = _current_version(con, entry_id, version)
    entry = {**{f: old[f] for f in FIELDS}, **data, "entry_id": entry_id}
    if old["kind"] == "adjustment":
        raise UserError("Delete this adjustment and set the balance again.")
    if entry["kind"] != old["kind"] and "refund" in (entry["kind"], old["kind"]):
        raise UserError("A refund cannot be turned into another kind of entry.")
    if (entry["kind"] == "opening") != (old["kind"] == "opening"):
        raise UserError("An opening balance cannot be turned into another kind of entry.")
    if old["kind"] == "opening" and entry["account_id"] != old["account_id"]:
        raise UserError("An opening balance belongs to its account.")
    entry = validate(con, entry, old, today)
    if all(entry[f] == old[f] for f in FIELDS):
        return
    refunds = refunds_of(con, entry_id)
    if refunds:
        if entry["kind"] != "expense":
            raise UserError("Delete the refunds first. They belong to this expense.")
        if entry["amount_sen"] < sum(r["amount_sen"] for r in refunds):
            raise UserError("The amount cannot be less than what was refunded.")
        if entry["date"] > min(r["date"] for r in refunds):
            raise UserError("The purchase cannot be dated after its refund.")
    _record(con, entry)
    if entry["category_id"] != old["category_id"]:
        for refund in refunds:  # a refund always follows its purchase's category
            _record(con, {**refund, "category_id": entry["category_id"]})


def delete(con: Any, entry_id: str, version: int) -> None:
    old = _current_version(con, entry_id, version)
    if old["kind"] == "opening":
        raise UserError("Change the opening balance instead of deleting it.")
    if refunds_of(con, entry_id):
        raise UserError("Delete the refunds first. They belong to this expense.")
    _record(con, old, deleted=True)


def balances(con: Any) -> dict[int, int]:
    rows = con.execute(
        "SELECT account_id, SUM(amount_sen) AS sen FROM posting WHERE account_id IS NOT NULL GROUP BY account_id"
    )
    return {r["account_id"]: r["sen"] for r in rows}


def set_balance(con: Any, account_id: int, actual_sen: int, today: date) -> None:
    difference = actual_sen - balances(con).get(account_id, 0)
    if difference:
        add(con, {"kind": "adjustment", "date": today.isoformat(), "amount_sen": difference,
                  "account_id": account_id}, today)


def verify(con: Any) -> None:
    """Rebuild every entry's postings and compare them with the stored ones. Raises ValueError."""
    if con.execute("SELECT 1 FROM posting GROUP BY journal_id HAVING SUM(amount_sen) <> 0").fetchone():
        raise ValueError("a journal does not balance")
    if con.execute("PRAGMA main.foreign_key_check").fetchone():
        raise ValueError("a record points at something missing")
    stored: dict[tuple[str, str, Any], int] = defaultdict(int)
    for r in con.execute(
        "SELECT j.entry_id, p.account_id, p.category_id, p.equity, p.amount_sen "
        "FROM posting p JOIN journal j ON j.id = p.journal_id"
    ):
        column = next(c for c in ("account_id", "category_id", "equity") if r[c] is not None)
        stored[r["entry_id"], column, r[column]] += r["amount_sen"]
    expected = {
        (r["entry_id"], *target): sen
        for r in con.execute("SELECT * FROM current_entry")
        for target, sen in postings(dict(r)).items()
    }
    if {k: v for k, v in stored.items() if v} != expected:
        raise ValueError("postings do not match the entries")
