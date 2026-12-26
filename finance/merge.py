"""Bringing in another device's changes, and the list of things only the person can settle."""

import hashlib
import re
from collections import defaultdict
from collections.abc import Iterable, Iterator
from datetime import date, datetime, timedelta
from itertools import combinations, takewhile
from typing import Any

from finance import changes, ledger, plans, records
from finance.changes import Change
from finance.errors import UserError

UUID = re.compile(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}")
DAY = r"\d{4}-\d{2}-\d{2}"
ITEM = {"budget": re.compile(UUID.pattern + r"\|\d{4}-\d{2}"), "skip": re.compile(rf"{UUID.pattern}\|{DAY}")}
TEXT = {"name": 60, "note": 300}


def _checked(c: Change) -> Change:
    """A paired phone is trusted, but a faulty one must not leave records the app cannot read."""
    item = ITEM.get(c.kind, UUID)
    sound = (
        c.kind in changes.KINDS and UUID.fullmatch(c.device) and type(c.seq) is int and c.seq > 0
        and (c.kind == "check" and len(c.item) < 500 or item.fullmatch(c.item))
        and c.deleted in (0, 1) and set(c.data) == set(changes.FIELDS[c.kind])
        and all(UUID.fullmatch(d) and type(n) is int for d, n in c.seen.items())
        and all(len(c.data[f]) <= size for f, size in TEXT.items() if f in c.data)
        and all(value is None or type(value) in (str, int) for value in c.data.values())
        and all(type(value) in (int, type(None)) for f, value in c.data.items() if f.endswith("_sen"))
        and datetime.fromisoformat(c.recorded_at).utcoffset() is not None
    )
    if not sound:
        raise ValueError("a change is not in the expected form")
    for f in ("date", "first", "last", "by_date", "finished_on"):
        if c.data.get(f) is not None and date.fromisoformat(c.data[f]).isoformat() != c.data[f]:
            raise ValueError("a change has a bad date")
    if c.kind == "entry":  # raises unless both sides of the entry balance
        ledger.postings(c.data)
    return c


def missing(con: Any, theirs: dict[str, int]) -> list[Change]:
    """What this device has that the other one has not seen."""
    rows = con.execute("SELECT * FROM change ORDER BY device, seq")
    return [c for c in map(changes.read, rows) if c.seq > theirs.get(c.device, 0)]


def bring_in(con: Any, incoming: Iterable[Change]) -> int:
    """Add another device's changes and update the tables. The caller's transaction makes it all or nothing."""
    known, new = changes.seen(con), []
    for c in sorted(incoming, key=lambda c: (c.device, c.seq)):
        if c.seq <= known.get(c.device, 0):
            continue
        if c.seq != known.get(c.device, 0) + 1 or c.device == changes.this_device(con):
            raise ValueError("some changes are missing")
        changes.insert(con, _checked(c))
        known[c.device] = c.seq
        new.append(c)
    if any(n > known.get(d, 0) for c in new for d, n in c.seen.items()):
        raise ValueError("some changes are missing")
    # In the order they were made, so that accounts and categories are listed alike on every device.
    new.sort(key=lambda c: (changes.KINDS.index(c.kind), c.recorded_at, c.device, c.seq))
    touched = dict.fromkeys((c.kind, c.item) for c in new)
    for kind, item in touched:
        settle(con, kind, item)
    _settle_names(con, {kind for kind, _ in touched})
    return len(new)


def _settle_names(con: Any, kinds: set[str]) -> None:
    for table in kinds & {"account", "category"}:
        records.settle_names(con, table)


def settle(con: Any, kind: str, item: str) -> None:
    """Make this device's table show the version that counts."""
    top = changes.newest(changes.of_item(con, kind, item))[0]
    if kind in ("device", "check"):
        return
    if kind in ("account", "category"):
        fields = changes.FIELDS[kind][1:]
        values = [top.data[f] for f in fields]
        if con.execute(f"SELECT 1 FROM {kind} WHERE uid = ?", (item,)).fetchone():  # nosec B608
            con.execute(f"UPDATE {kind} SET {', '.join(f'{f} = ?' for f in fields)} WHERE uid = ?",  # nosec B608
                        (*values, item))
        else:
            con.execute(
                f"INSERT INTO {kind} (uid, name, {', '.join(fields)}) VALUES (?, ?, ?, ?)",  # nosec B608
                (item, item, *values))
        return  # the caller settles the names, once all are in
    data = changes.inward(con, top.data)
    if kind == "budget":
        category, month = item.split("|")
        records.put_limit(con, changes.number(con, "category", category), month, data["limit_sen"])
    elif shown(con, kind, item) != (top.deleted, top.data):
        if kind == "entry":
            ledger.put(con, {**data, "entry_id": item}, bool(top.deleted), top.recorded_at)
        else:
            named = ("plan_id", "due") if kind == "skip" else (f"{kind}_id",)
            keys = dict(zip(named, item.split("|"), strict=True))
            plans.put(con, kind, keys, data, bool(top.deleted), top.recorded_at)


def shown(con: Any, kind: str, item: str) -> tuple[int, dict[str, Any]] | None:
    """An item as this device's tables have it, in the form the list of changes uses."""
    fields = changes.FIELDS[kind]
    if kind in ("account", "category"):
        row = con.execute(f"SELECT *, 0 AS deleted FROM {kind} WHERE uid = ?", (item,)).fetchone()  # nosec B608
    elif kind == "budget":
        row = con.execute(
            "SELECT b.*, 0 AS deleted FROM budget b JOIN category c ON c.id = b.category_id "
            "WHERE c.uid || '|' || b.month = ?", (item,)).fetchone()
    else:
        key = "plan_id || '|' || due" if kind == "skip" else f"{kind}_id"
        row = con.execute(
            f"SELECT * FROM {kind}_version WHERE {key} = ? ORDER BY version DESC LIMIT 1", (item,)  # nosec B608
        ).fetchone()
    if row is None:
        return None
    data = changes.outward(con, dict(row))
    return row["deleted"], {f: data[f] for f in fields}


def verify(con: Any) -> None:
    """Check the postings, then that every table shows what the list of changes says. Raises ValueError."""
    ledger.verify(con)
    items = changes.by_item(con)
    called = {table: records.names(con, table) for table in ("account", "category")}
    counted: dict[str, int] = defaultdict(int)
    for (kind, item), past in items.items():
        if kind in ("device", "check"):
            continue
        top = changes.newest(past)[0]
        data = {**top.data, "name": called[kind][item]} if kind in called else top.data
        if shown(con, kind, item) != (top.deleted, data):
            raise ValueError("a record does not match the list of changes")
        counted[kind] += 1
    for kind, source in (("account", "account"), ("category", "category"), ("budget", "budget"),
                         ("entry", "(SELECT DISTINCT entry_id FROM entry_version)"),
                         ("plan", "(SELECT DISTINCT plan_id FROM plan_version)"),
                         ("skip", "(SELECT DISTINCT plan_id, due FROM skip_version)"),
                         ("goal", "(SELECT DISTINCT goal_id FROM goal_version)")):
        if con.execute(f"SELECT COUNT(*) FROM {source}").fetchone()[0] != counted[kind]:  # nosec B608
            raise ValueError("a record is missing from the list of changes")


def fingerprint(con: Any) -> str:
    """Equal on two devices only when the same versions count and every balance agrees."""
    lines = [f"{kind} {item} {changes.newest(past)[0].id}" for (kind, item), past in changes.by_item(con).items()]
    uid = {r["id"]: r["uid"] for r in con.execute("SELECT id, uid FROM account")}
    lines += [f"balance {uid[key]} {sen}" for key, sen in ledger.balances(con).items()]
    return hashlib.sha256("\n".join(sorted(lines)).encode()).hexdigest()


def history(con: Any, entry_id: str) -> list[dict[str, Any]]:
    """Every version of an entry from every device, the one that counts first."""
    past = sorted(changes.of_item(con, "entry", entry_id), key=lambda c: (c.recorded_at, c.device, c.seq))
    past = sorted(past, key=lambda c: c.id == changes.newest(past)[0].id)
    return [{"entry_id": entry_id, "version": n, "deleted": c.deleted, "recorded_at": c.recorded_at,
             **changes.inward(con, c.data)} for n, c in reversed(list(enumerate(past, 1)))]


# Things to check

def _crossed(a: Change, b: Change) -> bool:
    return not a.knew(b) and not b.knew(a)


def to_check(con: Any) -> list[dict[str, Any]]:
    """Everything the merge could not know. Until the person answers, nothing has been thrown away."""
    items = changes.by_item(con)
    done = {item for kind, item in items if kind == "check"}
    return [c for c in _questions(con, items) if c["key"] not in done]


def _questions(con: Any, items: dict[tuple[str, str], list[Change]]) -> Iterator[dict[str, Any]]:
    tops = {key: changes.newest(past) for key, past in items.items()}
    device = {item: ends[0].data["name"] for (kind, item), ends in tops.items() if kind == "device"}

    def show(c: Change) -> dict[str, Any]:
        data = changes.inward(con, c.data)
        return {"id": c.id, "deleted": c.deleted, "recorded_at": c.recorded_at,
                "device": device.get(c.device, ""), "data": data}

    for (kind, item), ends in tops.items():
        differ = {(c.deleted, changes.compact(None if c.deleted else c.data)) for c in ends}
        if len(differ) > 1:
            yield {"type": "edited", "key": f"edited|{kind}|{item}", "kind": kind, "item": item,
                   "versions": [show(c) for c in ends]}

    entries = {item: ends[0] for (kind, item), ends in tops.items() if kind == "entry" and not ends[0].deleted}
    first = {item: min(items["entry", item], key=lambda c: (c.recorded_at, c.id)) for item in entries}

    def ask(kind: str, *ids: str, **more: Any) -> dict[str, Any]:
        return {"type": kind, "key": "|".join((kind, *ids)), "entries": [
            ledger.current(con, i) for i in ids if i in entries], **more}

    # The same purchase typed on both devices
    alike = defaultdict(list)
    for item, c in entries.items():
        if c.data["kind"] in ("income", "expense", "transfer"):
            alike[tuple(c.data[f] for f in ("kind", "date", "amount_sen", "account_id", "to_account_id"))].append(item)
    for group in alike.values():
        for a, b in combinations(sorted(group), 2):
            if first[a].device != first[b].device and _crossed(first[a], first[b]):
                yield ask("twice", a, b)

    # A corrected balance that could not include the other device's entries
    corrections = {i: c for i, c in entries.items() if c.data["kind"] == "adjustment"}
    for item, c in corrections.items():
        account = c.data["account_id"]
        late = [o for i, o in entries.items() if i != item and _crossed(c, o) and o.data["date"] <= c.data["date"]
                and account in (o.data["account_id"], o.data["to_account_id"]) and o.data["kind"] != "opening"]
        again = any(o.knew(c) and all(o.knew(x) for x in late) for o in corrections.values()
                    if o.data["account_id"] == account)
        if late and not again:
            yield ask("balance", item)

    # Refunds that no longer fit their purchase
    refunds = defaultdict(list)
    for item, c in entries.items():
        if c.data["kind"] == "refund":
            refunds[c.data["refund_of"]].append(item)
    for bought, ids in refunds.items():
        c = entries.get(bought)
        if (c is None or c.data["kind"] != "expense"
                or sum(entries[i].data["amount_sen"] for i in ids) > c.data["amount_sen"]
                or min(entries[i].data["date"] for i in ids) < c.data["date"]):
            yield ask("refund", bought, *sorted(ids))

    # Entries dated before their account's opening balance
    opened = {c.data["account_id"]: c for c in entries.values() if c.data["kind"] == "opening"}
    for item, c in sorted(entries.items()):
        for account in (c.data["account_id"], c.data["to_account_id"]):
            if account in opened and c.data["date"] < opened[account].data["date"]:
                yield ask("early", item)
                break

    sums = ledger.balances(con)
    for row in con.execute("SELECT * FROM account WHERE archived = 1 ORDER BY id"):
        if sums.get(row["id"], 0):
            yield {"type": "closed", "key": f"closed|{row['uid']}", "account_id": row["id"]}

    for table in ("account", "category"):
        for row in con.execute(f"SELECT * FROM {table} ORDER BY id"):  # nosec B608
            if row["name"] != tops[table, row["uid"]][0].data["name"]:
                yield {"type": "name", "key": f"name|{table}|{row['uid']}", "kind": table, "id": row["id"]}

    # One due date paid twice, or both paid and skipped
    skips = {item for (kind, item), ends in tops.items() if kind == "skip" and not ends[0].deleted}
    horizon = date.today() + timedelta(days=400)
    for (kind, item), past in items.items():
        if kind != "plan":
            continue
        dues = {d.isoformat() for c in past for d in plans.until(c.data, horizon)}
        for due in sorted(dues):
            used = takewhile(lambda i: ("entry", i) in items, plans.entry_ids(item, due))
            paid = [i for i in used if i in entries]
            if len(paid) > 1:
                yield ask("paid", *paid, plan_id=item, due=due)
            elif paid and f"{item}|{due}" in skips:
                yield ask("skipped", *paid, plan_id=item, due=due)


def answer(con: Any, key: str, keep: str | None) -> None:
    """Keep one version of an item edited on both devices, or note that something else is fine as it is."""
    question = next((q for q in to_check(con) if q["key"] == key), None)
    if question is None:
        raise UserError("That was already settled. Reload to see it.", 409)
    if question["type"] != "edited":
        changes.write(con, "check", key, {})
        return
    kind, item = question["kind"], question["item"]
    chosen = next((c for c in changes.of_item(con, kind, item) if c.id == keep), None)
    if chosen is None or keep not in [v["id"] for v in question["versions"]]:
        raise UserError("Choose which one to keep.")
    changes.write(con, kind, item, chosen.data, bool(chosen.deleted))
    settle(con, kind, item)
    _settle_names(con, {kind})
