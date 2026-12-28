"""The one-way copy for the virtual economy. It only ever writes outwards.

The game gets its own file, the inbox, with its own key. Each row holds a random ID, a version, a kind, a date,
an amount and, for a refund, the ID of its expense. What to send is worked out by comparing the records with
the inbox, so it does not matter whether a change came from this PC, the phone or a restored backup.
"""

import importlib
import logging
import secrets
import uuid
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from datetime import date
from pathlib import Path
from typing import Any, NamedTuple

from finance.errors import UserError
from finance.store import KeyStore, Store, WindowsKeyStore

sql: Any = importlib.import_module("sqlcipher3.dbapi2")  # it ships no type information
log = logging.getLogger("finance")
CONTRACT = 1
SWITCH = "game-link"  # in `meta`, so it is never synced or backed up, and a restore turns it off
SHOWN = 20

INBOX = (
    "CREATE TABLE feed (id TEXT NOT NULL, contract INTEGER NOT NULL, start TEXT NOT NULL)",
    """CREATE TABLE event (
        seq INTEGER PRIMARY KEY AUTOINCREMENT,
        contract INTEGER NOT NULL,
        event_id TEXT NOT NULL,
        version INTEGER NOT NULL CHECK (version > 0),
        kind TEXT NOT NULL CHECK (kind IN ('income', 'expense', 'refund', 'loan_interest', 'fee', 'deleted')),
        date TEXT NOT NULL,
        amount_sen INTEGER NOT NULL CHECK (amount_sen > 0 OR (kind = 'deleted' AND amount_sen = 0)),
        refund_of TEXT,
        UNIQUE (event_id, version),
        CHECK ((kind = 'refund') = (refund_of IS NOT NULL))
    )""",
    "CREATE TRIGGER event_no_update BEFORE UPDATE ON event BEGIN SELECT RAISE(ABORT, 'the inbox only grows'); END",
    "CREATE TRIGGER event_no_delete BEFORE DELETE ON event BEGIN SELECT RAISE(ABORT, 'the inbox only grows'); END",
)


class LinkKeyStore(WindowsKeyStore):
    """The inbox's own key. The game reads this one and never the key of the records."""

    service = "CapitalWorld link"


class PracticeKeyStore:
    """For made-up data only: the key lies beside the inbox, where a practice game can find it."""

    def __init__(self, folder: Path):
        self.path = folder / "practice-key.txt"

    def get(self) -> str | None:
        return self.path.read_text() if self.path.exists() else None

    def set(self, key: str) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(key)


class Fact(NamedTuple):
    """All the game may know about one entry."""

    kind: str
    date: str
    amount_sen: int
    refund_of: str | None = None


def facts(con: Any, start: str) -> dict[str, Fact]:
    """What the game should know now. Openings, adjustments and moves between own accounts are left out."""
    found: dict[str, Fact] = {}
    rows = con.execute(
        "SELECT e.entry_id, e.kind, e.date, e.amount_sen, e.fee_sen, e.refund_of, a.type AS paid_to "
        "FROM current_entry e LEFT JOIN account a ON a.id = e.to_account_id "
        "WHERE e.date >= ? AND e.kind IN ('income', 'expense', 'transfer', 'refund') "
        "ORDER BY e.kind = 'refund', e.date, e.entry_id",
        (start,),
    )
    left: dict[str, int] = {}
    for r in rows:
        if r["kind"] in ("income", "expense"):
            found[r["entry_id"]] = Fact(r["kind"], r["date"], r["amount_sen"])
            if r["kind"] == "expense":
                left[r["entry_id"]] = r["amount_sen"]
        elif r["kind"] == "transfer" and r["fee_sen"]:
            kind = "loan_interest" if r["paid_to"] == "loan" else "fee"
            found[r["entry_id"]] = Fact(kind, r["date"], r["fee_sen"])
        elif r["kind"] == "refund":
            # Only against an expense the game has seen, and never more than it. Edits that crossed between
            # two devices can break that until the person settles them.
            amount = min(r["amount_sen"], left.get(r["refund_of"], 0))
            if amount:
                left[r["refund_of"]] -= amount
                found[r["entry_id"]] = Fact("refund", r["date"], amount, r["refund_of"])
    return found


def steps(sent: dict[str, Fact], wanted: dict[str, Fact]) -> list[tuple[str, Fact]]:
    """The changes that lead from one to the other, in an order that never leaves a refund above its expense."""
    gone = {key: Fact("deleted", old.date, 0) for key, old in sent.items()
            if old.kind != "deleted" and key not in wanted}
    less: list[tuple[str, Fact]] = []
    middle: list[tuple[str, Fact]] = []
    more: list[tuple[str, Fact]] = []
    for key, fact in gone.items():
        (less if sent[key].kind == "refund" else middle).append((key, fact))
    for key, fact in wanted.items():
        old = sent.get(key)
        if old == fact:
            continue
        if old and old.kind == "refund" and fact.refund_of != old.refund_of:
            less.append((key, Fact("deleted", old.date, 0)))
            old = None
        if fact.kind != "refund":
            middle.append((key, fact))
        elif old and old.kind == "refund" and fact.amount_sen <= old.amount_sen:
            less.append((key, fact))
        else:
            more.append((key, fact))
    return less + middle + more


class GameLink:
    def __init__(self, store: Store, folder: Path, keys: KeyStore):
        self.store, self.path, self.keys = store, folder / "inbox.db", keys
        self.problem = False
        store.on_change = self.push

    @contextmanager
    def _inbox(self) -> Iterator[Any]:
        """One all-or-nothing change to the inbox."""
        con = sql.connect(str(self.path), isolation_level=None)
        try:
            con.row_factory = sql.Row
            con.execute(f"PRAGMA key = \"x'{self.keys.get()}'\"")
            con.execute("BEGIN IMMEDIATE")
            yield con
            con.execute("COMMIT")
        finally:
            con.close()  # undoes an unfinished change

    def _start_date(self) -> str | None:
        """When the inbox begins, or None if there is no usable inbox."""
        if not self.path.exists() or self.keys.get() is None:
            return None
        try:
            with self._inbox() as con:
                feed = con.execute("SELECT contract, start FROM feed").fetchone()
        except sql.DatabaseError:
            return None
        return feed["start"] if feed and feed["contract"] == CONTRACT else None

    def _is_on(self, con: Any) -> bool:
        return con.execute("SELECT 1 FROM meta WHERE key = ?", (SWITCH,)).fetchone() is not None

    def _sent(self, con: Any) -> dict[str, tuple[int, Fact]]:
        rows = con.execute("SELECT * FROM event ORDER BY seq")
        return {r["event_id"]: (r["version"], Fact(r["kind"], r["date"], r["amount_sen"], r["refund_of"]))
                for r in rows}

    # The records are always opened first, which also holds their lock, so two pushes never cross.

    def push(self) -> None:
        """Bring the inbox up to date if the link is on. A failure here must never fail a save."""
        try:
            with self.store.read() as records:
                if self._is_on(records):
                    self._send(records)
                self.problem = False
        except Exception as error:  # noqa: BLE001
            log.error("The game's copy was not updated: %s", type(error).__name__)
            self.problem = True

    def _send(self, records: Any) -> None:
        if not self.path.exists():
            raise FileNotFoundError
        with self._inbox() as inbox:
            start = inbox.execute("SELECT start FROM feed").fetchone()["start"]
            sent = self._sent(inbox)
            versions = {key: version for key, (version, _) in sent.items()}
            for key, fact in steps({key: fact for key, (_, fact) in sent.items()}, facts(records, start)):
                versions[key] = versions.get(key, 0) + 1
                inbox.execute(
                    "INSERT INTO event (contract, event_id, version, kind, date, amount_sen, refund_of) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (CONTRACT, key, versions[key], *fact),
                )

    def turn_on(self, start: str, today: date) -> None:
        """Start sharing. An inbox that already exists keeps its first date, so nothing is counted twice."""
        try:
            begin = date.fromisoformat(start)
        except ValueError:
            raise UserError("Enter a valid date.") from None
        if begin > today:
            raise UserError("Choose today or an earlier date.")
        with self.store.read():
            if self._start_date() is None:
                self._create(begin.isoformat())
            with self.store.write() as con:
                con.execute("INSERT OR REPLACE INTO meta VALUES (?, 'on')", (SWITCH,))  # saving this also sends

    def turn_off(self) -> None:
        with self.store.write() as con:
            con.execute("DELETE FROM meta WHERE key = ?", (SWITCH,))

    def _create(self, start: str) -> None:
        self.forget()
        if self.path.exists():
            raise UserError("Close the virtual economy, then try again.")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._inbox() as con:
            for statement in INBOX:
                con.execute(statement)
            con.execute("INSERT INTO feed VALUES (?, ?, ?)", (str(uuid.uuid4()), CONTRACT, start))

    def forget(self) -> None:
        """Remove the inbox. Its key changes first, so a leftover file is unreadable."""
        self.keys.set(secrets.token_hex(32))
        with suppress(OSError):  # Windows refuses while the game is reading it
            self.path.unlink()

    def status(self, start: str) -> dict[str, Any]:
        """The switch, and exactly the rows that the game has or would get."""
        with self.store.read() as con:
            first = self._start_date()
            start = first or start
            shared = facts(con, start)
            on = self._is_on(con)
        rows = sorted(({"id": key, **fact._asdict()} for key, fact in shared.items()),
                      key=lambda r: (r["date"], r["id"]), reverse=True)
        return {"on": on, "start": start, "fixed": first is not None,
                "problem": on and (self.problem or first is None),
                "count": len(rows), "rows": rows[:SHOWN]}
