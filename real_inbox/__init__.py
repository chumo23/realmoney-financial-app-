"""The game's side of the one-way link: reads the inbox and nothing else.

This package must never import the finance app or learn where the real records are. It cannot write to the inbox.
"""

import importlib
import os
from pathlib import Path
from typing import Any, NamedTuple

sql: Any = importlib.import_module("sqlcipher3.dbapi2")  # it ships no type information
CONTRACT = 1
KINDS = {"income", "expense", "refund", "loan_interest", "fee", "deleted"}


class InboxError(Exception):
    """The inbox is missing, damaged, locked with another key, or in a form this game does not know."""


class Event(NamedTuple):
    seq: int
    event_id: str
    version: int
    kind: str
    date: str
    amount_sen: int
    refund_of: str | None


class Batch(NamedTuple):
    feed: str  # changes when the finance app starts a new inbox. Earlier events are then finished with
    start: str
    events: list[Event]


def windows_inbox() -> Path:
    """Where the finance app keeps the inbox. It is not the folder of the real records."""
    return Path(os.environ["LOCALAPPDATA"]) / "CapitalWorldLink" / "inbox.db"


def windows_key() -> str | None:
    """The inbox's own key, from Windows Credential Manager. It does not open the real records."""
    import keyring

    return keyring.get_password("CapitalWorld link", "database-key")


def read(path: Path, key: str | None, after: int = 0) -> Batch:
    """Every event after a sequence number, oldest first. Apply them in this order."""
    if not path.exists() or key is None:
        raise InboxError("nothing is shared yet")
    if len(key) != 64 or set(key) - set("0123456789abcdef"):
        raise InboxError("the inbox key is damaged")
    con = sql.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True, isolation_level=None)
    try:
        con.execute(f"PRAGMA key = \"x'{key}'\"")
        con.execute("BEGIN")
        feed, contract, start = con.execute("SELECT id, contract, start FROM feed").fetchone()
        rows = con.execute(
            "SELECT contract, seq, event_id, version, kind, date, amount_sen, refund_of "
            "FROM event WHERE seq > ? ORDER BY seq", (after,)
        ).fetchall()
    except sql.DatabaseError:
        raise InboxError("the inbox could not be read") from None
    finally:
        con.close()
    if contract != CONTRACT or any(r[0] != CONTRACT or r[4] not in KINDS for r in rows):
        raise InboxError("the finance app is newer than this game")
    return Batch(feed, start, [Event(*r[1:]) for r in rows])
