"""Pairing and syncing through the door a phone uses, with a made-up phone on the other side."""

import hashlib
import json
from datetime import date
from urllib.parse import parse_qs, urlsplit

import pytest
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi.testclient import TestClient

from finance import changes, ledger, merge, phone, records
from finance.api import create_app
from finance.changes import Change
from finance.errors import UserError
from finance.phone import Phone, b64, derive, seal, unb64, unseal
from finance.store import MemoryKeyStore, Store

TODAY = date(2026, 12, 24)


class Clock:
    at = 0.0

    def __call__(self):
        return self.at


class Pocket:
    """A phone: its own records, and the other half of the pairing."""

    def __init__(self, folder, door):
        self.store, self.door = Store(folder, MemoryKeyStore()), door
        self.private = ec.generate_private_key(ec.SECP256R1())
        self.public = b64(self.private.public_key().public_bytes(
            serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint))
        self.key, self.id = b"", ""

    def scan(self, link):
        q = parse_qs(urlsplit(link).query)
        self.secret = unb64(q["s"][0])

    def knock(self, name="Pixel"):
        code = derive(self.secret, b"", "code")
        answer = self.door.post("/pair", json={
            "offer": hashlib.sha256(b"capitalworld offer" + self.secret).hexdigest()[:32],
            "sealed": seal(code, "pair", {"public": self.public, "name": name})})
        if answer.status_code != 200:
            return None
        told = unseal(code, "paired", answer.text)
        point = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), unb64(told["public"]))
        self.key = derive(self.private.exchange(ec.ECDH(), point), self.secret, "key")
        self.id = told.get("id", "")
        return told["state"]

    @property
    def digits(self):
        return f"{int.from_bytes(derive(self.key, self.secret, 'digits', 4), 'big') % 1_000_000:06}"

    def ask(self, **body):
        body = {"ask": "1", "seen": {}, "changes": [], **body}
        return self.door.post("/sync", json={"phone": self.id, "sealed": seal(self.key, "sync", body)})

    def tell(self, **body):
        answer = self.ask(**body)
        assert answer.status_code == 200
        return unseal(self.key, "synced", answer.text)

    def sync(self, **body):
        with self.store.read() as con:
            mine = [c._asdict() for c in merge.missing(con, {})]
            told = self.tell(seen=changes.seen(con), changes=mine, **body)
        with self.store.write() as con:
            merge.bring_in(con, [Change(**c) for c in told["changes"]])
            assert told["fingerprint"] == merge.fingerprint(con)
        return told

    def spend(self, sen):
        spend(self.store, sen)


def spend(store, sen):
    with store.write() as con:
        bank = con.execute("SELECT id FROM account WHERE name = 'Bank'").fetchone()[0]
        food = con.execute("SELECT id FROM category WHERE name = 'Food'").fetchone()[0]
        ledger.add(con, {"kind": "expense", "date": "2026-12-10", "amount_sen": sen, "account_id": bank,
                         "category_id": food}, TODAY)


def bank(store):
    with store.read() as con:
        return ledger.balances(con)[con.execute("SELECT id FROM account WHERE name = 'Bank'").fetchone()[0]]


def door_of(link, host="192.168.1.20"):
    return TestClient(link.app(), base_url="http://192.168.1.10:5211", client=(host, 50_000))


@pytest.fixture(autouse=True)
def quiet_network(monkeypatch):
    """No real port is opened in these tests."""
    monkeypatch.setattr(phone, "addresses", lambda: ["192.168.1.10"])
    monkeypatch.setattr(Phone, "open", lambda self: None)


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def pc(tmp_path, clock):
    store = Store(tmp_path / "pc", MemoryKeyStore())
    with store.write() as con:
        records.add_account(con, "Bank", "bank", 100_000, "2026-01-01", TODAY)
    return Phone(store, clock)


@pytest.fixture
def pocket(tmp_path, pc):
    return Pocket(tmp_path / "phone", door_of(pc))


@pytest.fixture
def paired(pc, pocket):
    pair(pc, pocket)
    pocket.store.adopt([Change(**c) for c in pocket.tell()["changes"]])
    return pocket


def pair(pc, pocket):
    pc.start_pairing()
    pocket.scan(pc.status()["offer"]["link"])
    assert pocket.knock() == "asking"
    pc.decide(True)
    assert pocket.knock() == "allowed"


def test_both_screens_show_the_same_number_and_nothing_is_paired_before_yes(pc, pocket):
    pc.start_pairing()
    pocket.scan(pc.status()["offer"]["link"])
    assert pocket.knock() == "asking"
    offer = pc.status()["offer"]
    assert (offer["digits"], offer["name"]) == (pocket.digits, "Pixel")
    assert pc.status()["phone"] is None
    pocket.id = pc.offer.id
    assert pocket.ask().status_code == 403
    pc.decide(False)
    assert pocket.knock() is None


def test_a_second_phone_cannot_use_the_same_code(pc, pocket, tmp_path):
    pc.start_pairing()
    pocket.scan(pc.status()["offer"]["link"])
    pocket.knock()
    other = Pocket(tmp_path / "other", pocket.door)
    other.secret = pocket.secret
    assert other.knock() is None
    assert pc.status()["offer"]["digits"] == pocket.digits


def test_a_code_runs_out_and_a_wrong_one_does_nothing(pc, pocket, clock):
    pc.start_pairing()
    pocket.scan(pc.status()["offer"]["link"])
    right, pocket.secret = pocket.secret, bytes(16)
    assert pocket.knock() is None
    pocket.secret, clock.at = right, 301
    assert pocket.knock() is None
    assert pc.status()["offer"] is None


def test_edits_on_both_sides_arrive(pc, paired):
    spend(pc.store, 1_000)
    paired.spend(250)
    paired.sync()
    assert bank(pc.store) == bank(paired.store) == 98_750
    assert pc.status()["phone"]["synced_at"]
    assert pc.status()["offer"] is None  # the code on the screen is spent


def test_a_lost_answer_and_a_repeated_request_change_nothing_twice(pc, paired):
    paired.spend(250)
    with paired.store.read() as con:
        mine, seen = [c._asdict() for c in merge.missing(con, {})], changes.seen(con)
    sealed = seal(paired.key, "sync", {"ask": "1", "seen": seen, "changes": mine})
    for _ in range(3):  # the same bytes again, as someone listening on the network could send
        assert paired.door.post("/sync", json={"phone": paired.id, "sealed": sealed}).status_code == 200
    assert bank(pc.store) == 99_750
    paired.sync()
    assert bank(paired.store) == 99_750


def test_a_removed_phone_is_turned_away(pc, paired):
    pc.remove()
    assert paired.ask().status_code == 403
    assert pc.status()["phone"] is None


def test_only_one_phone_at_a_time(pc, paired):
    with pytest.raises(UserError):
        pc.start_pairing()


@pytest.mark.parametrize("path", ["restore", "erase"])
def test_restoring_or_erasing_ends_the_pairing(pc, paired, path):
    app = TestClient(create_app(pc.store, "tok", 5210, today=lambda: TODAY, phone=pc),
                     base_url="http://127.0.0.1:5210", headers={"X-Session-Token": "tok"})
    words = b"three made-up words"
    if path == "erase":
        answer = app.post("/api/erase", json={"confirm": "ERASE"})
    else:
        data = app.post("/api/backup", json={"passphrase": words.decode()}).content
        answer = app.post("/api/restore", content=len(words).to_bytes(4, "big") + words + data)
    assert answer.status_code < 300, answer.text
    assert paired.ask().status_code == 403


def test_damaged_changes_are_refused_whole(pc, paired):
    before = bank(pc.store)
    paired.spend(250)
    with paired.store.read() as con:
        mine = [c._asdict() for c in merge.missing(con, {})]
        seen = changes.seen(con)
    bad = json.loads(json.dumps(mine))
    entry = next(c for c in reversed(bad) if c["kind"] == "entry" and c["data"]["amount_sen"] == 250)
    entry["data"]["amount_sen"] = -5
    assert paired.tell(seen=seen, changes=bad)["refused"]
    assert bank(pc.store) == before
    assert pc.status()["phone"]["problem"] == "refused"
    paired.sync()
    assert pc.status()["phone"]["problem"] is None


def test_a_mismatch_reported_by_the_phone_is_shown(pc, paired):
    paired.sync(differs=True)
    assert pc.status()["phone"]["problem"] == "differs"


def test_strangers_and_nonsense_get_the_same_refusal(pc, paired):
    door = paired.door
    for path, body in [("/sync", b""), ("/sync", b"[]"), ("/sync", b"{}"), ("/pair", b"null"),
                       ("/sync", b"[" * 100_000), ("/api", b"{}"), ("/pair", b"x" * 5_000),
                       ("/sync", json.dumps({"phone": paired.id, "sealed": "AAAA"}).encode()),
                       ("/sync", json.dumps({"phone": "é", "sealed": 5}).encode())]:
        answer = door.post(path, content=body)
        assert (answer.status_code, answer.content) == (403, b""), (path, body[:20])
    assert door.get("/sync").status_code in (403, 405)
    assert door_of(pc, "8.8.8.8").post("/sync", json={}).status_code == 403


def test_a_message_opens_only_for_its_purpose():
    key = bytes(32)
    with pytest.raises(InvalidTag):
        unseal(key, "sync", seal(key, "synced", {}))


def test_a_new_pc_takes_over_the_phones_records(tmp_path, paired):
    paired.spend(250)
    new = Phone(Store(tmp_path / "new", MemoryKeyStore()))
    paired.door = door_of(new)
    pair(new, paired)
    paired.sync(fill=True)
    assert bank(new.store) == 99_750
    paired.sync(fill=True)  # the first answer got lost
    assert bank(new.store) == 99_750


def test_a_pc_with_its_own_records_is_never_overwritten(tmp_path, paired):
    other = Store(tmp_path / "other-pc", MemoryKeyStore())
    with other.write() as con:
        records.add_account(con, "Bank", "bank", 500, "2026-01-01", TODAY)
    link = Phone(other)
    paired.door = door_of(link)
    pair(link, paired)
    with paired.store.read() as con:
        mine = [c._asdict() for c in merge.missing(con, {})]
        told = paired.tell(seen=changes.seen(con), changes=mine, fill=True)
    assert told["refused"]
    assert bank(other) == 500
