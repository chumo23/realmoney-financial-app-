"""The encrypted database file: opening, backup, restore and erase."""

import importlib
import os
import secrets
import shutil
import threading
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Protocol

from finance import changes, merge, records
from finance.errors import UserError
from finance.schema import DEFAULT_CATEGORIES, SCHEMA, SCHEMA_VERSION, TABLES, UPGRADES

sql: Any = importlib.import_module("sqlcipher3.dbapi2")  # it ships no type information
MIN_PASSPHRASE = 12
RECOVER = "To start again and restore a backup, run: python -m finance --recover"


class KeyStore(Protocol):
    def get(self) -> str | None: ...
    def set(self, key: str) -> None: ...


class WindowsKeyStore:
    """Keeps the database key in Windows Credential Manager."""

    service = "CapitalWorld finance"

    def get(self) -> str | None:
        import keyring

        return keyring.get_password(self.service, "database-key")

    def set(self, key: str) -> None:
        import keyring

        keyring.set_password(self.service, "database-key", key)


class MemoryKeyStore:
    """For tests and demo mode."""

    def __init__(self) -> None:
        self.key: str | None = None

    def get(self) -> str | None:
        return self.key

    def set(self, key: str) -> None:
        self.key = key


def _connect(path: Path, key: str) -> Any:
    if len(key) != 64 or any(c not in "0123456789abcdef" for c in key):
        raise UserError(f"The saved database key is damaged. {RECOVER}", 500)
    con = sql.connect(str(path), isolation_level=None)
    con.row_factory = sql.Row
    con.execute(f"PRAGMA key = \"x'{key}'\"")
    try:
        con.execute("SELECT COUNT(*) FROM sqlite_master").fetchone()
        con.execute("PRAGMA foreign_keys = ON")
        con.execute("PRAGMA synchronous = FULL")
    except sql.DatabaseError:
        con.close()
        raise UserError(f"Your records could not be opened with the saved key. {RECOVER}", 500) from None
    return con


def set_aside(folder: Path) -> None:
    """Keep an unreadable file under another name, so the app can start and take a backup."""
    path = folder / "ledger.db"
    if path.exists():
        path.rename(folder / f"ledger-unreadable-{datetime.now():%Y%m%d-%H%M%S}.db")


def _create_schema(con: Any) -> None:
    con.executescript(f"BEGIN; {SCHEMA} PRAGMA user_version = {SCHEMA_VERSION}; COMMIT;")


class Store:
    def __init__(self, folder: Path, keys: KeyStore):
        self.folder = folder
        self.path = folder / "ledger.db"
        self.previous = folder / "ledger-before-restore.db"
        self.older = folder / "ledger-before-upgrade.db"
        self._keys = keys
        self._lock = threading.RLock()
        self.on_change: Callable[[], None] = lambda: None  # told after every saved change
        folder.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._create()
        with self.read() as con:
            version = con.execute("PRAGMA user_version").fetchone()[0]
        if version in UPGRADES:
            self._upgrade(version)
        elif version != SCHEMA_VERSION:
            raise UserError("These records were made by a newer version of the app.", 500)

    def _upgrade(self, version: int) -> None:
        """Add the newer tables in one step. A copy of the file from before is kept."""
        shutil.copyfile(self.path, self.older)
        with self.read() as con:
            try:
                while version < SCHEMA_VERSION:
                    added = UPGRADES[version]
                    version += 1
                    con.executescript(f"BEGIN IMMEDIATE; {added}")
                    if version == 3:
                        changes.start(con)
                        merge.verify(con)
                    con.execute(f"PRAGMA user_version = {version}")
                    con.execute("COMMIT")
            except BaseException:
                if con.in_transaction:
                    con.execute("ROLLBACK")
                raise

    def _key(self) -> str:
        key = self._keys.get()
        if key is None:
            raise UserError(
                "The key for your records is missing from Windows Credential Manager. "
                f"Nothing was changed. {RECOVER}",
                500,
            )
        return key

    def _build(self, fill: Callable[[Any], None]) -> Path:
        """Make a complete new database beside the live one, so a failure leaves the live one alone."""
        new = self.folder / "ledger-new.db"
        new.unlink(missing_ok=True)
        con = _connect(new, self._key())
        try:
            _create_schema(con)
            fill(con)
        except BaseException:
            con.close()
            new.unlink(missing_ok=True)
            raise
        con.close()
        return new

    def _create(self) -> None:
        if self._keys.get() is None:
            self._keys.set(secrets.token_hex(32))

        def fill(con: Any) -> None:
            con.execute("BEGIN")
            changes.new_device(con)
            for kind, names in DEFAULT_CATEGORIES.items():
                for name in names:
                    records.add_category(con, name, kind)
            con.execute("COMMIT")

        os.replace(self._build(fill), self.path)

    @contextmanager
    def read(self) -> Iterator[Any]:
        with self._lock:
            con = _connect(self.path, self._key())
            try:
                yield con
            finally:
                con.close()

    @contextmanager
    def write(self) -> Iterator[Any]:
        """One all-or-nothing change."""
        with self.read() as con:
            con.execute("BEGIN IMMEDIATE")
            try:
                yield con
                con.execute("COMMIT")
            except BaseException:
                if con.in_transaction:
                    con.execute("ROLLBACK")
                raise
        self.on_change()

    def backup(self, target: Path, passphrase: str) -> None:
        if len(passphrase) < MIN_PASSPHRASE:
            raise UserError(f"Use a passphrase of at least {MIN_PASSPHRASE} characters.")
        with self.read() as con:
            merge.verify(con)
            target.unlink(missing_ok=True)
            target.touch()
            con.execute("ATTACH DATABASE ? AS copy KEY ?", (str(target), passphrase))
            tables = con.execute(
                "SELECT name, sql FROM main.sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
            con.execute("BEGIN")
            for row in tables:
                if row["name"] not in TABLES:
                    continue
                con.execute(row["sql"].replace("CREATE TABLE ", "CREATE TABLE copy.", 1))
            for table in TABLES:
                # Names come from the fixed list above.
                con.execute(f"INSERT INTO copy.{table} SELECT * FROM main.{table}")  # nosec B608
            con.execute(f"PRAGMA copy.user_version = {SCHEMA_VERSION}")
            con.execute("COMMIT")
            con.execute("DETACH DATABASE copy")

    def restore(self, source: Path, passphrase: str) -> None:
        """Replace all records with a backup, after checking it. The replaced file is kept once."""
        def fill(con: Any) -> None:
            con.execute("ATTACH DATABASE ? AS copy KEY ?", (str(source), passphrase))
            try:
                version = con.execute("PRAGMA copy.user_version").fetchone()[0]
            except sql.DatabaseError:
                raise UserError("That passphrase does not open this file, or it is not a backup.") from None
            if version > SCHEMA_VERSION:
                raise UserError("This backup was made by a newer version of the app.")
            con.execute("BEGIN")
            for table, since in TABLES.items():
                if since > version:
                    continue
                kept = {r["name"] for r in con.execute(f"PRAGMA copy.table_info({table})")}
                columns = ", ".join(r["name"] for r in con.execute(f"PRAGMA main.table_info({table})")
                                    if r["name"] in kept)
                con.execute(
                    f"INSERT INTO main.{table} ({columns}) SELECT {columns} FROM copy.{table}"  # nosec B608
                )
            if version < 3:
                changes.start(con)
            else:
                changes.new_device(con)
            con.execute("COMMIT")
            con.execute("DETACH DATABASE copy")
            merge.verify(con)

        self._replace(fill, "This backup is damaged. Your current records were not changed.")

    def adopt(self, everything: Iterable[changes.Change]) -> None:
        """Replace all records with another device's. The replaced file is kept once."""
        def fill(con: Any) -> None:
            con.execute("BEGIN")
            changes.new_device(con)
            merge.bring_in(con, everything)
            con.execute("COMMIT")
            merge.verify(con)

        self._replace(fill, "The other device's records are damaged. Nothing here was changed.")

    def _replace(self, fill: Callable[[Any], None], problem: str) -> None:
        with self._lock:
            try:
                new = self._build(fill)
            except (sql.DatabaseError, ValueError):
                raise UserError(problem) from None
            os.replace(self.path, self.previous)
            os.replace(new, self.path)
        self.on_change()

    def erase(self) -> None:
        """Delete every record and change the key, so any leftover copy on this PC is unreadable."""
        with self._lock:
            for path in (self.older, self.previous, self.path):
                path.unlink(missing_ok=True)
            self._keys.set(secrets.token_hex(32))
            self._create()
