"""The one-way link, from made-up records to the inbox to the game's own ledger."""

import hashlib
import importlib
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from hypothesis import given, settings
from hypothesis import strategies as st

import real_inbox
from finance import ledger
from finance.api import create_app
from finance.demo import fill
from finance.game_link import Fact, GameLink, facts, steps
from finance.store import MemoryKeyStore, Store, sql
from tests.finance.test_finance import PASSPHRASE, TODAY, Book

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "research_prototype"))
simulation: Any = importlib.import_module("capitalworld_sim.ledger")
RealEvent, VirtualLedger = simulation.RealEvent, simulation.VirtualLedger

START = "2026-12-01"


class Side:
    """Both ends: the finance app with its link, and a game that remembers how far it has read."""

    def __init__(self, folder):
        self.store = Store(folder / "records", MemoryKeyStore())
        self.link = GameLink(self.store, folder / "link", MemoryKeyStore())
        self.game, self.after = VirtualLedger(), 0

    def read(self, after=0):
        return real_inbox.read(self.link.path, self.link.keys.get(), after).events

    def play(self):
        events = self.read(self.after)
        for e in events:
            assert self.game.sync(RealEvent(e.event_id, e.version, e.kind, e.amount_sen, e.refund_of))
            self.after = e.seq
        assert self.game.balanced()
        return events

    @property
    def worth(self):
        return self.game.balances["cash"] + self.game.balances["sync_owed"]


@pytest.fixture
def side(tmp_path):
    return Side(tmp_path)


def test_off_until_turned_on(side):
    with side.store.write() as con:
        book = Book(con)
        book.add("income", 100_00, book.account("Bank"), category="Salary")
    assert not side.link.path.exists()
    assert not side.link.status(START)["on"]


def test_only_the_agreed_facts_cross(side):
    side.link.turn_on(START, TODAY)
    with side.store.write() as con:
        book = Book(con)
        bank, loan = book.account("Secret bank", opening=900_00), book.account("Secret loan", "loan", -500_00)
        wallet = book.account("Secret wallet", "ewallet")
        book.add("income", 100_00, bank, category="Salary", when="2026-11-30")  # before the start
        old = book.add("expense", 50_00, bank, category="Food", when="2026-11-30")
        book.add("refund", 10_00, bank, refund_of=old)  # its expense is unknown to the game
        book.add("income", 3000_00, bank, category="Salary", note="Secret employer")
        shoes = book.add("expense", 200_00, bank, category="Shopping", note="Secret shop")
        book.add("refund", 50_00, bank, refund_of=shoes)
        book.add("transfer", 70_00, bank, to_account_id=wallet)
        book.add("transfer", 80_00, bank, to_account_id=wallet, fee_sen=1_00, category="Fees")
        book.add("transfer", 300_00, bank, to_account_id=loan, fee_sen=40_00, category="Loan interest")
    assert sorted((e.kind, e.amount_sen) for e in side.play()) == [
        ("expense", 200_00), ("fee", 1_00), ("income", 3000_00), ("loan_interest", 40_00), ("refund", 50_00)]
    assert side.worth == 3000_00 - 200_00 + 50_00 - 1_00 - 40_00
    con = sql.connect(str(side.link.path))
    con.execute(f"PRAGMA key = \"x'{side.link.keys.get()}'\"")
    dump = str([con.execute(f"SELECT * FROM {t}").fetchall() for t in ("feed", "event")])
    con.close()
    assert "Secret" not in dump and "Salary" not in dump and "Food" not in dump
    assert set(real_inbox.Event._fields) == {
        "seq", "event_id", "version", "kind", "date", "amount_sen", "refund_of"}


def test_corrections_and_deletions_follow_and_replay_is_harmless(side):
    side.link.turn_on(START, TODAY)
    with side.store.write() as con:
        book = Book(con)
        bank = book.account("Bank")
        shoes = book.add("expense", 200_00, bank, category="Shopping")
        back = book.add("refund", 150_00, bank, refund_of=shoes)
    side.play()
    with side.store.write() as con:
        book = Book(con)
        book.edit(back, amount_sen=20_00)
        book.edit(shoes, amount_sen=30_00)
    side.play()
    assert side.worth == -10_00
    with side.store.write() as con:
        book = Book(con)
        book.edit(shoes, date="2026-12-01", amount_sen=25_00)
    for e in side.read():  # everything again, from the start
        side.game.sync(RealEvent(e.event_id, e.version, e.kind, e.amount_sen, e.refund_of))
    assert side.worth == -5_00
    before = len(side.read())
    side.link.push()
    side.link.push()
    assert len(side.read()) == before


def test_stop_and_share_again_fills_the_gap_once(side):
    side.link.turn_on(START, TODAY)
    with side.store.write() as con:
        book = Book(con)
        bank = book.account("Bank")
        book.add("income", 10_00, bank, category="Salary")
    side.link.turn_off()
    with side.store.write() as con:
        Book(con).add("income", 5_00, bank, category="Salary")
    assert len(side.play()) == 1
    side.link.turn_on("2026-12-20", TODAY)  # the first date stays
    assert side.link.status(START)["start"] == START
    side.play()
    assert side.worth == 15_00


def test_restore_turns_it_off_and_sharing_again_stays_right(side, tmp_path):
    side.link.turn_on(START, TODAY)
    with side.store.write() as con:
        book = Book(con)
        bank = book.account("Bank")
        pay = book.add("income", 10_00, bank, category="Salary")
    side.store.backup(tmp_path / "b.db", PASSPHRASE)
    with side.store.write() as con:
        Book(con).edit(pay, amount_sen=99_00)
        Book(con).add("income", 1_00, bank, category="Salary")
    side.play()
    side.store.restore(tmp_path / "b.db", PASSPHRASE)  # its version numbers are lower
    assert not side.link.status(START)["on"]
    assert side.play() == []
    side.link.turn_on(START, TODAY)
    side.play()
    assert side.worth == 10_00


def test_a_broken_inbox_never_fails_a_save(side):
    side.link.turn_on(START, TODAY)
    side.link.path.write_bytes(b"broken" * 1000)
    with side.store.write() as con:
        book = Book(con)
        book.add("income", 10_00, book.account("Bank"), category="Salary")
    assert side.link.status(START)["problem"]
    side.link.turn_on(START, TODAY)
    assert not side.link.status(START)["problem"]
    assert len(side.read()) == 1


def test_the_game_cannot_write_or_open_the_records(side):
    side.link.turn_on(START, TODAY)
    fill(side.store, TODAY)
    sums = [hashlib.sha256(p.read_bytes()).hexdigest() for p in (side.store.path, side.link.path)]
    assert side.play()
    assert sums == [hashlib.sha256(p.read_bytes()).hexdigest() for p in (side.store.path, side.link.path)]
    for key in (side.link.keys.get(), "0" * 64, None):
        with pytest.raises(real_inbox.InboxError):
            real_inbox.read(side.store.path, key)
    con = sql.connect(f"{side.link.path.as_uri()}?mode=ro", uri=True)
    con.execute(f"PRAGMA key = \"x'{side.link.keys.get()}'\"")
    with pytest.raises(sql.OperationalError):
        con.execute("INSERT INTO feed VALUES ('x', 1, 'x')")
    con.close()
    code = "import sys, real_inbox; print([m for m in sys.modules if m.split('.')[0] == 'finance'])"
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "[]"


def test_nothing_is_shared_before_the_owner_says_so(side):
    """Real records start with sharing off, and only the switch in Settings turns it on."""
    fill(side.store, TODAY)
    side.link.push()
    assert not side.link.path.exists() and side.link.keys.get() is None
    source = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "finance").glob("*.py"))
    assert source.count(".turn_on(") == 1  # the route behind the switch


def client_for(side, game):
    app = create_app(side.store, "tok", 5210, today=lambda: TODAY, game=game)
    return TestClient(app, base_url="http://127.0.0.1:5210", headers={"X-Session-Token": "tok"})


def test_routes(side):
    fill(side.store, TODAY)
    client = client_for(side, side.link)
    preview = client.get("/api/game", params={"start": START}).json()
    assert not preview["on"] and preview["count"] > 0 and not side.link.path.exists()
    assert set(preview["rows"][0]) == {"id", "kind", "date", "amount_sen", "refund_of"}
    assert client.put("/api/game", json={"start": "2027-01-01"}).status_code == 400
    assert client.put("/api/game", json={"start": START}).status_code == 200
    assert len(side.read()) == preview["count"]
    assert client.post("/api/erase", json={"confirm": "ERASE"}).status_code == 200
    assert not side.link.path.exists()
    assert not client.get("/api/game").json()["on"]


def test_without_a_link_the_app_offers_nothing(side):
    client = client_for(side, None)
    assert client.get("/api/game").json() is None
    assert client.put("/api/game", json={"start": START}).status_code == 404


KEYS = st.sampled_from("abcd")
PLAIN = st.tuples(st.sampled_from(["income", "expense", "fee"]), st.integers(1, 20))
STATE = st.tuples(st.dictionaries(KEYS, PLAIN), st.dictionaries(
    st.sampled_from("wxyzab"), st.tuples(KEYS, st.integers(1, 20))))


@settings(deadline=None, max_examples=400)
@given(st.lists(STATE, min_size=1, max_size=6))
def test_no_order_of_changes_is_ever_refused(states):
    """Any jump between two sets of records reaches the game without an error, and the money adds up."""
    game, sent, versions = VirtualLedger(), {}, {}
    for plain, refunds in states:
        wanted = {k: Fact(kind, START, sen) for k, (kind, sen) in plain.items()}
        left = {k: f.amount_sen for k, f in wanted.items() if f.kind == "expense"}
        for key, (of, sen) in refunds.items():
            amount = min(sen, left.get(of, 0))
            if amount and key not in wanted:
                left[of] -= amount
                wanted[key] = Fact("refund", START, amount, of)
        for key, fact in steps(sent, wanted):
            versions[key] = versions.get(key, 0) + 1
            assert game.sync(RealEvent(key, versions[key], fact.kind, fact.amount_sen, fact.refund_of))
            sent[key] = fact
        assert {k: f for k, f in sent.items() if f.kind != "deleted"} == wanted
        net = sum(f.amount_sen * (1 if f.kind in ("income", "refund") else -1) for f in wanted.values())
        assert game.balances["cash"] + game.balances["sync_owed"] == net


def test_a_refund_never_exceeds_its_expense_after_crossed_edits(side):
    """Two devices can leave refunds above their expense until the person settles it."""
    with side.store.write() as con:
        book = Book(con)
        bank = book.account("Bank")
        shoes = book.add("expense", 100_00, bank, category="Shopping")
        book.add("refund", 60_00, bank, refund_of=shoes)
        entry = ledger.current(con, shoes)
        assert entry is not None
        ledger.put(con, {**entry, "amount_sen": 40_00}, False, "2026-12-24T00:00:00+00:00")
        assert facts(con, START)[shoes].amount_sen == 40_00
        assert [f.amount_sen for f in facts(con, START).values() if f.kind == "refund"] == [40_00]
