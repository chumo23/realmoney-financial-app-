"""The list of changes that devices exchange. Each device works out its own tables and balances from it.

A change holds the whole item as it became, the device that made it, and how much of every other device's
list that device had seen. From that, any two copies agree on which version counts and which edits were
made without knowing about each other. Accounts and categories go by made-up text IDs here, because their
numbers differ between devices.
"""

import json
import uuid
from collections import defaultdict
from collections.abc import Iterable
from datetime import UTC, datetime
from typing import Any, NamedTuple

# Applied in this order, so that an account exists before the entries that use it.
KINDS = ("device", "account", "category", "budget", "entry", "plan", "skip", "goal", "check")
FIELDS = {
    "device": ("name",),
    "account": ("name", "type", "archived"),
    "category": ("name", "kind", "archived"),
    "budget": ("limit_sen",),
    "entry": ("kind", "date", "amount_sen", "account_id", "to_account_id", "category_id", "fee_sen",
              "refund_of", "note"),
    "plan": ("name", "kind", "amount_sen", "account_id", "to_account_id", "category_id", "fee_sen",
             "unit", "step", "first", "last"),
    "skip": (),
    "goal": ("name", "target_sen", "account_id", "by_date", "finished_on"),
    "check": (),
}
POINTS_AT = {"account_id": "account", "to_account_id": "account", "category_id": "category"}


class Change(NamedTuple):
    device: str
    seq: int
    kind: str
    item: str
    deleted: int
    recorded_at: str
    seen: dict[str, int]
    data: dict[str, Any]

    @property
    def id(self) -> str:
        return f"{self.device}:{self.seq}"

    def knew(self, other: "Change") -> bool:
        """Whether this change was made with the other one already in the list."""
        if self.device == other.device:
            return self.seq > other.seq
        return self.seen.get(other.device, 0) >= other.seq


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="microseconds")


def compact(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def this_device(con: Any) -> str:
    return con.execute("SELECT value FROM meta WHERE key = 'device'").fetchone()[0]


def new_device(con: Any) -> None:
    """A copy of the records counts as a new device, so two copies never number their changes alike."""
    con.execute("INSERT OR REPLACE INTO meta VALUES ('device', ?)", (str(uuid.uuid4()),))


def seen(con: Any) -> dict[str, int]:
    return {r[0]: r[1] for r in con.execute("SELECT device, MAX(seq) FROM change GROUP BY device")}


def insert(con: Any, c: Change) -> None:
    con.execute(
        "INSERT INTO change (device, seq, kind, item, deleted, recorded_at, seen, data) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (c.device, c.seq, c.kind, c.item, c.deleted, c.recorded_at, compact(c.seen), compact(c.data)),
    )


def write(con: Any, kind: str, item: str, data: dict[str, Any], deleted: bool = False, at: str = "") -> None:
    """Note a change made on this device."""
    known, me = seen(con), this_device(con)
    seq = known.pop(me, 0) + 1
    insert(con, Change(me, seq, kind, item, int(deleted), at or now(), known,
                       {f: data[f] for f in FIELDS[kind]}))


def read(row: Any) -> Change:
    return Change(row["device"], row["seq"], row["kind"], row["item"], row["deleted"], row["recorded_at"],
                  json.loads(row["seen"]), json.loads(row["data"]))


def of_item(con: Any, kind: str, item: str) -> list[Change]:
    rows = con.execute("SELECT * FROM change WHERE kind = ? AND item = ?", (kind, item))
    return [read(r) for r in rows]


def by_item(con: Any) -> dict[tuple[str, str], list[Change]]:
    found: dict[tuple[str, str], list[Change]] = defaultdict(list)
    for row in con.execute("SELECT * FROM change ORDER BY device, seq"):
        change = read(row)
        found[change.kind, change.item].append(change)
    return found


def newest(changes: Iterable[Change]) -> list[Change]:
    """The versions nobody has replaced, the one that counts first. More than one means edits crossed.

    A kept item beats a deleted one, then the later edit wins. Device and number only break a tie.
    """
    changes = list(changes)
    ends = [c for c in changes if not any(o.knew(c) for o in changes if o is not c)]
    return sorted(ends, key=lambda c: (not c.deleted, c.recorded_at, c.device, c.seq), reverse=True)


# Between the numbers in this device's tables and the text IDs in the list

def outward(con: Any, row: dict[str, Any]) -> dict[str, Any]:
    row = dict(row)
    for field, table in POINTS_AT.items():
        if row.get(field) is not None:
            found = con.execute(f"SELECT uid FROM {table} WHERE id = ?", (row[field],)).fetchone()  # nosec B608
            row[field] = found[0]
    return row


def inward(con: Any, data: dict[str, Any]) -> dict[str, Any]:
    data = dict(data)
    for field, table in POINTS_AT.items():
        if data.get(field) is not None:
            data[field] = number(con, table, data[field])
    return data


def number(con: Any, table: str, uid: str) -> int:
    found = con.execute(f"SELECT id FROM {table} WHERE uid = ?", (uid,)).fetchone()  # nosec B608
    if found is None:
        raise ValueError("a change points at something missing")
    return found[0]


def start(con: Any) -> None:
    """Begin the list from records written before it existed. Runs once, when they are upgraded."""
    new_device(con)
    for table in ("account", "category"):
        for (key,) in con.execute(f"SELECT id FROM {table}").fetchall():  # nosec B608
            con.execute(f"UPDATE {table} SET uid = ? WHERE id = ?", (str(uuid.uuid4()), key))  # nosec B608
    me, seq = this_device(con), 0

    def note(kind: str, item: str, row: Any, deleted: int = 0, at: str = "") -> None:
        nonlocal seq
        seq += 1
        data = outward(con, dict(row))
        insert(con, Change(me, seq, kind, item, deleted, at or began, {}, {f: data[f] for f in FIELDS[kind]}))

    began = con.execute("SELECT MIN(recorded_at) FROM entry_version").fetchone()[0] or now()
    for table in ("account", "category"):
        for row in con.execute(f"SELECT * FROM {table} ORDER BY id").fetchall():  # nosec B608
            note(table, row["uid"], row)
    for row in con.execute("SELECT b.*, c.uid FROM budget b JOIN category c ON c.id = b.category_id").fetchall():
        note("budget", f"{row['uid']}|{row['month']}", row)
    for kind in ("entry", "plan", "skip", "goal"):
        for row in con.execute(f"SELECT * FROM {kind}_version ORDER BY recorded_at, version").fetchall():  # nosec B608
            item = f"{row['plan_id']}|{row['due']}" if kind == "skip" else row[f"{kind}_id"]
            note(kind, item, row, row["deleted"], row["recorded_at"])
