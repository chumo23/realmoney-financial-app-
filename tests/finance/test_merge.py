"""Two copies of made-up records, changed apart and brought together."""

import json
import os
import random
import uuid
from contextlib import contextmanager
from datetime import UTC, date, datetime, timedelta

import pytest

from finance import changes, ledger, merge, plans, records, reports
from finance.demo import fill
from finance.errors import UserError
from finance.store import MemoryKeyStore, Store, sql

TODAY = date(2026, 12, 24)
ROUNDS = int(os.environ.get("MERGE_ROUNDS", "25"))


class Device:
    """One copy, with its own clock."""

    def __init__(self, con, clock):
        self.con, self.clock = con, clock

    def rows(self, query, *values):
        return [dict(r) for r in self.con.execute(query, values)]

    def account(self, name):
        return self.rows("SELECT id FROM account WHERE name = ?", name)[0]["id"]

    def category(self, name):
        return self.rows("SELECT id FROM category WHERE name = ?", name)[0]["id"]

    def spend(self, sen, account="Bank", when="2026-12-10", category="Food", key=None):
        return ledger.add(self.con, {"kind": "expense", "date": when, "amount_sen": sen, "account_id":
                                     self.account(account), "category_id": self.category(category)}, TODAY, key)

    def version(self, key):
        entry = ledger.current(self.con, key)
        assert entry is not None
        return entry["version"]

    def edit(self, key, **change):
        ledger.edit(self.con, key, self.version(key), change, TODAY)

    def delete(self, key):
        ledger.delete(self.con, key, self.version(key))

    def balance(self, name="Bank"):
        return ledger.balances(self.con).get(self.account(name), 0)

    def asks(self):
        return [q["type"] for q in merge.to_check(self.con)]


def send(source, target):
    """What a sync does in one direction."""
    target.con.execute("BEGIN")
    merge.bring_in(target.con, merge.missing(source.con, changes.seen(target.con)))
    target.con.execute("COMMIT")


def together(a, b):
    send(a, b)
    send(b, a)
    for device in (a, b):
        merge.verify(device.con)
    assert merge.fingerprint(a.con) == merge.fingerprint(b.con)
    assert {q["key"] for q in merge.to_check(a.con)} == {q["key"] for q in merge.to_check(b.con)}


@contextmanager
def pair(folder, prepare):
    first, second = (Store(folder / name, MemoryKeyStore()) for name in ("pc", "phone"))
    with first.write() as con:
        prepare(con)
    with first.read() as con:
        second.adopt(merge.missing(con, {}))
    with first.read() as one, second.read() as two:
        yield one, two


@pytest.fixture
def devices(tmp_path, monkeypatch):
    clock = {"at": datetime(2026, 12, 24, tzinfo=UTC)}

    def tick():
        clock["at"] += timedelta(seconds=1)
        return clock["at"].isoformat(timespec="microseconds")

    monkeypatch.setattr(changes, "now", tick)

    def prepare(con):
        records.add_account(con, "Bank", "bank", 100_000, "2026-01-01", TODAY)
        records.add_account(con, "Cash", "cash", 5_000, "2026-01-01", TODAY)

    with pair(tmp_path, prepare) as (one, two):
        yield Device(one, clock), Device(two, clock)


def test_new_entries_from_both_sides_are_all_kept(devices):
    pc, phone = devices
    pc.spend(1_000)
    phone.spend(250, "Cash")
    phone.spend(400)
    together(pc, phone)
    assert (pc.balance(), pc.balance("Cash")) == (phone.balance(), phone.balance("Cash")) == (98_600, 4_750)
    assert pc.asks() == []


def test_edits_to_one_entry_on_both_sides_use_the_later_and_ask(devices):
    pc, phone = devices
    lunch = pc.spend(1_000)
    together(pc, phone)
    pc.edit(lunch, amount_sen=1_100)
    phone.edit(lunch, amount_sen=1_200)
    together(pc, phone)
    assert pc.balance() == phone.balance() == 98_800
    question = merge.to_check(pc.con)[0]
    assert [v["data"]["amount_sen"] for v in question["versions"]] == [1_200, 1_100]
    assert [v["amount_sen"] for v in merge.history(phone.con, lunch)] == [1_200, 1_100, 1_000]
    merge.answer(pc.con, question["key"], question["versions"][1]["id"])
    together(pc, phone)
    assert pc.balance() == phone.balance() == 98_900 and pc.asks() == phone.asks() == []


def test_both_sides_settling_the_same_question_the_same_way_does_not_ask_again(devices):
    pc, phone = devices
    lunch = pc.spend(1_000)
    together(pc, phone)
    pc.edit(lunch, amount_sen=1_100)
    phone.edit(lunch, amount_sen=1_200)
    together(pc, phone)
    for device in devices:
        question = merge.to_check(device.con)[0]
        merge.answer(device.con, question["key"], question["versions"][0]["id"])
    together(pc, phone)
    assert pc.asks() == []


def test_an_edit_beats_a_deletion_and_asks(devices):
    pc, phone = devices
    lunch = pc.spend(1_000)
    together(pc, phone)
    phone.edit(lunch, amount_sen=1_200)
    pc.delete(lunch)
    together(pc, phone)
    assert pc.balance() == 98_800 and pc.asks() == ["edited"]
    question = merge.to_check(pc.con)[0]
    merge.answer(pc.con, question["key"], next(v["id"] for v in question["versions"] if v["deleted"]))
    together(pc, phone)
    assert phone.balance() == 100_000 and phone.asks() == []


def test_one_bill_paid_on_both_sides_counts_once(devices):
    pc, phone = devices
    key = str(uuid.uuid4())
    plan = {"name": "Rent", "kind": "expense", "amount_sen": 9_000, "account_id": pc.account("Bank"),
            "to_account_id": None, "category_id": pc.category("Housing"), "fee_sen": 0, "unit": "month", "step": 1,
            "next": "2026-12-20", "last": None}
    plans.save_plan(pc.con, key, 0, plan, TODAY)
    together(pc, phone)

    def pay(device, sen, due="2026-12-20"):
        plans.record(device.con, key, due, {"kind": "expense", "date": "2026-12-20", "amount_sen": sen,
                     "account_id": device.account("Bank"), "category_id": device.category("Housing")}, TODAY)

    pay(pc, 9_000)
    pay(phone, 9_000)
    together(pc, phone)
    assert pc.balance() == 91_000 and pc.asks() == []
    pay(pc, 9_000, "2027-01-20")
    pay(phone, 9_500, "2027-01-20")
    together(pc, phone)
    assert pc.balance() == 81_500 and pc.asks() == ["edited"]
    pay(pc, 9_000, "2027-02-20")
    plans.skip(phone.con, key, "2027-02-20")
    together(pc, phone)
    assert sorted(pc.asks()) == ["edited", "skipped"] and pc.balance() == 72_500


def test_a_payment_deleted_and_recorded_again_while_edited_elsewhere_is_reported_as_paid_twice(devices):
    pc, phone = devices
    key = str(uuid.uuid4())
    plans.save_plan(pc.con, key, 0, {
        "name": "Rent", "kind": "expense", "amount_sen": 9_000, "account_id": pc.account("Bank"),
        "to_account_id": None, "category_id": pc.category("Housing"), "fee_sen": 0, "unit": "month", "step": 1,
        "next": "2026-12-20", "last": None}, TODAY)
    paid = {"kind": "expense", "date": "2026-12-20", "amount_sen": 9_000, "account_id": pc.account("Bank"),
            "category_id": pc.category("Housing")}
    entry = plans.record(pc.con, key, "2026-12-20", paid, TODAY)
    together(pc, phone)
    phone.edit(entry, note="December")
    pc.delete(entry)
    plans.record(pc.con, key, "2026-12-20", paid, TODAY)
    together(pc, phone)
    assert sorted(pc.asks()) == ["edited", "paid"]


def test_the_same_purchase_typed_twice_is_kept_and_asked_about(devices):
    pc, phone = devices
    a, b = pc.spend(1_000), phone.spend(1_000)
    for _ in range(2):  # two alike on one device are no surprise
        pc.spend(700)
    together(pc, phone)
    assert pc.balance() == 96_600 and pc.asks() == ["twice"]
    question = merge.to_check(pc.con)[0]
    assert {e["entry_id"] for e in question["entries"]} == {a, b}
    merge.answer(pc.con, question["key"], None)
    together(pc, phone)
    assert phone.asks() == []


def test_a_balance_corrected_before_the_other_entries_arrived_is_asked_about(devices):
    pc, phone = devices
    phone.spend(2_000)
    ledger.set_balance(pc.con, pc.account("Bank"), 98_000, TODAY)  # the bank already showed the phone's purchase
    together(pc, phone)
    assert pc.balance() == 96_000 and pc.asks() == phone.asks() == ["balance"]
    ledger.set_balance(phone.con, phone.account("Bank"), 98_000, TODAY)
    together(pc, phone)
    assert pc.balance() == 98_000 and pc.asks() == []


def test_refunds_that_together_exceed_the_purchase(devices):
    pc, phone = devices
    shoes = pc.spend(10_000)
    together(pc, phone)
    for device, sen in ((pc, 6_000), (phone, 7_000)):
        ledger.add(device.con, {"kind": "refund", "date": "2026-12-12", "amount_sen": sen,
                                "account_id": device.account("Bank"), "refund_of": shoes}, TODAY)
    together(pc, phone)
    assert pc.asks() == ["refund"] and pc.balance() == 103_000


def test_a_refund_whose_purchase_was_deleted_elsewhere(devices):
    pc, phone = devices
    shoes = pc.spend(10_000)
    together(pc, phone)
    pc.delete(shoes)
    ledger.add(phone.con, {"kind": "refund", "date": "2026-12-12", "amount_sen": 1_000,
                           "account_id": phone.account("Bank"), "refund_of": shoes}, TODAY)
    together(pc, phone)
    assert pc.asks() == ["refund"]
    for month in ("2026-12", "2026-11"):
        s = reports.statement(pc.con, month)
        assert s["change_sen"] == s["net_sen"] + s["opening_sen"] + s["adjustment_sen"] + s["refund_timing_sen"]


def test_one_name_for_two_accounts_keeps_both(devices):
    pc, phone = devices
    for device, sen in ((pc, 100), (phone, 200)):
        records.add_account(device.con, "Wallet", "ewallet", sen, "2026-12-01", TODAY)
        records.add_category(device.con, "Pets", "expense")
    together(pc, phone)
    for device in devices:
        assert (device.balance("Wallet"), device.balance("Wallet (2)")) == (100, 200)
    assert pc.asks() == ["name", "name"]
    records.change(phone.con, "account", phone.account("Wallet"), "Main wallet", False)
    records.change(phone.con, "category", phone.category("Pets (2)"), "Vet", False)
    together(pc, phone)
    assert (pc.balance("Main wallet"), pc.balance("Wallet")) == (100, 200) and pc.asks() == []


def test_an_account_closed_on_one_side_and_used_on_the_other(devices):
    pc, phone = devices
    ledger.set_balance(pc.con, pc.account("Cash"), 0, TODAY)
    records.change(pc.con, "account", pc.account("Cash"), "Cash", True)
    phone.spend(500, "Cash")
    together(pc, phone)
    assert sorted(pc.asks()) == ["balance", "closed"] and pc.balance("Cash") == -500


def test_an_entry_before_a_starting_date_that_moved(devices):
    pc, phone = devices
    opening = next(r["entry_id"] for r in pc.rows("SELECT * FROM current_entry WHERE kind = 'opening' AND "
                                                   "account_id = ?", pc.account("Cash")))
    pc.edit(opening, date="2026-12-15")
    phone.spend(500, "Cash", "2026-12-10")
    together(pc, phone)
    assert pc.asks() == ["early"]


def test_a_budget_changed_on_both_sides(devices):
    pc, phone = devices
    for device, sen in ((pc, 50_000), (phone, 60_000)):
        records.set_limit(device.con, device.category("Food"), "2026-12", sen)
    together(pc, phone)
    assert pc.asks() == ["edited"]
    assert [b["limit_sen"] for b in reports.budgets(pc.con, "2026-12") if b["name"] == "Food"] == [60_000]


def test_sending_twice_or_after_a_broken_connection_adds_nothing(devices):
    pc, phone = devices
    phone.spend(1_000)
    batch = merge.missing(phone.con, changes.seen(pc.con))
    assert merge.bring_in(pc.con, batch) == 1
    assert merge.bring_in(pc.con, batch) == 0
    together(pc, phone)
    assert pc.balance() == 99_000


def test_gaps_and_faulty_changes_are_refused_whole(devices):
    pc, phone = devices
    phone.spend(1_000)
    phone.spend(2_000)
    one, two = merge.missing(phone.con, changes.seen(pc.con))
    before = merge.fingerprint(pc.con)
    bad = [
        [two],
        [one, two._replace(data={**two.data, "amount_sen": -5})],
        [one, two._replace(data={**two.data, "amount_sen": 1.5})],
        [one, two._replace(data={**two.data, "account_id": str(uuid.uuid4())})],
        [one, two._replace(data={**two.data, "date": "2026-02-30"})],
        [one, two._replace(data={**two.data, "note": "x" * 301})],
        [one, two._replace(data={**two.data, "extra": 1})],
        [one, two._replace(kind="posting")],
        [one, two._replace(item="1' OR 1")],
        [one, two._replace(recorded_at="yesterday")],
        [one, two._replace(seen={str(uuid.uuid4()): 3})],
        [one._replace(device=changes.this_device(pc.con), seq=10**6)],
    ]
    for batch in bad:
        pc.con.execute("BEGIN")
        with pytest.raises((ValueError, sql.DatabaseError)):
            merge.bring_in(pc.con, batch)
        pc.con.execute("ROLLBACK")
        assert merge.fingerprint(pc.con) == before
    merge.verify(pc.con)


def test_a_phone_starts_with_exactly_the_records_of_the_pc(tmp_path):
    with pair(tmp_path, lambda con: None) as (one, two):
        assert merge.fingerprint(one) == merge.fingerprint(two)
    store = Store(tmp_path / "full", MemoryKeyStore())
    fill(store, TODAY)
    phone = Store(tmp_path / "phone2", MemoryKeyStore())
    with store.read() as con:
        phone.adopt(merge.missing(con, {}))
        with phone.read() as other:
            assert merge.fingerprint(con) == merge.fingerprint(other)
            for month in ("2026-10", "2026-11", "2026-12"):
                assert reports.statement(con, month) == reports.statement(other, month)


def test_a_restored_copy_never_numbers_its_changes_like_the_original(tmp_path):
    store, copy = Store(tmp_path / "a", MemoryKeyStore()), tmp_path / "copy.db"
    fill(store, TODAY)
    store.backup(copy, "three made-up words")
    with store.read() as con:
        before = changes.this_device(con)
    store.restore(copy, "three made-up words")
    with store.read() as con:
        assert changes.this_device(con) != before


# Random changes on two devices whose clocks disagree and whose connection breaks

def act(device, rng):
    """One thing a person might do. Refusals are fine; the rules on one device are tested elsewhere."""
    con = device.con
    accounts = [r["id"] for r in device.rows("SELECT id FROM account")]
    groups = device.rows("SELECT * FROM category")
    entries = device.rows("SELECT * FROM current_entry")
    when = (TODAY - timedelta(days=rng.randrange(0, 60))).isoformat()
    # Few amounts, dates and names, so that the two sides often meet.
    sen = rng.choice((500, 1_000, 2_500, 10_000))
    spend = next(iter(rng.sample([c["id"] for c in groups if c["kind"] == "expense"][:4], 1)))
    earn = next(c["id"] for c in groups if c["kind"] == "income")
    what = rng.choice(("expense", "expense", "income", "transfer", "refund", "edit", "edit", "edit", "delete", "delete",
                       "adjust", "account", "rename", "close", "category", "hide", "budget", "plan", "replan", "pay",
                       "pay", "skip", "unskip", "unplan", "goal", "answer", "answer", "opening"))
    if what in ("expense", "income"):
        ledger.add(con, {"kind": what, "date": when, "amount_sen": sen, "account_id": rng.choice(accounts),
                         "category_id": spend if what == "expense" else earn}, TODAY)
    elif what == "transfer":
        ledger.add(con, {"kind": what, "date": when, "amount_sen": sen, "account_id": rng.choice(accounts),
                         "to_account_id": rng.choice(accounts), "fee_sen": rng.choice((0, 100)),
                         "category_id": spend}, TODAY)
    elif what == "refund" and entries:
        bought = rng.choice(entries)
        ledger.add(con, {"kind": what, "date": when, "amount_sen": sen, "account_id": rng.choice(accounts),
                         "refund_of": bought["entry_id"]}, TODAY)
    elif what == "edit" and entries:
        entry = rng.choice(entries)
        ledger.edit(con, entry["entry_id"], entry["version"], rng.choice((
            {"amount_sen": sen}, {"date": when}, {"note": rng.choice("ab")}, {"account_id": rng.choice(accounts)},
            {"category_id": spend})), TODAY)
    elif what == "opening":
        entry = rng.choice([e for e in entries if e["kind"] == "opening"])
        ledger.edit(con, entry["entry_id"], entry["version"], {"amount_sen": sen, "date": when}, TODAY)
    elif what == "delete" and entries:
        entry = rng.choice(entries)
        ledger.delete(con, entry["entry_id"], entry["version"])
    elif what == "adjust":
        ledger.set_balance(con, rng.choice(accounts), sen, TODAY)
    elif what == "account":
        records.add_account(con, rng.choice(("A", "b", "B", "A (2)")), rng.choice(("bank", "savings", "loan")), sen,
                            "2026-10-01", TODAY)
    elif what in ("rename", "close"):
        row = device.rows("SELECT * FROM account WHERE id = ?", rng.choice(accounts))[0]
        if what == "close":
            ledger.set_balance(con, row["id"], 0, TODAY)
        records.change(con, "account", row["id"], rng.choice(("A", "B", "C")) if what == "rename" else row["name"],
                       what == "close")
    elif what == "category":
        records.add_category(con, rng.choice(("Pets", "pets", "Vet")), "expense")
    elif what == "hide":
        row = rng.choice(groups)
        records.change(con, "category", row["id"], row["name"], not row["archived"])
    elif what == "budget":
        records.set_limit(con, spend, rng.choice(("2026-11", "2026-12")), rng.choice((None, sen)))
    elif what in ("plan", "replan", "pay", "skip", "unskip", "unplan"):
        view = plans.overview(con, TODAY)
        plan = {"name": "Bill", "kind": "expense", "amount_sen": sen, "account_id": rng.choice(accounts),
                "to_account_id": None, "category_id": spend, "fee_sen": 0, "unit": rng.choice(("week", "month")),
                "step": 1, "next": when, "last": None}
        if what == "plan" and len(view["plans"]) < 3:
            plans.save_plan(con, str(uuid.UUID(int=rng.getrandbits(128), version=4)), 0, plan, TODAY)
        elif what in ("replan", "unplan") and view["plans"]:
            old = rng.choice(view["plans"])
            if what == "replan":
                plans.save_plan(con, old["plan_id"], old["version"], plan, TODAY)
            else:
                plans.remove(con, "plan", old["plan_id"], old["version"])
        elif what == "pay" and view["due"]:
            due = view["due"][0]
            plans.record(con, due["plan_id"], due["due"], {
                "kind": "expense", "date": due["due"], "amount_sen": sen, "account_id": rng.choice(accounts),
                "category_id": spend}, TODAY)
        elif what == "skip" and view["due"]:
            plans.skip(con, view["due"][0]["plan_id"], view["due"][0]["due"])
        elif what == "unskip" and view["skipped"]:
            plans.unskip(con, view["skipped"][0]["plan_id"], view["skipped"][0]["due"])
    elif what == "goal":
        goals = plans.goals(con, TODAY)
        old = rng.choice([*goals, None])
        plans.save_goal(con, old["goal_id"] if old else str(uuid.UUID(int=rng.getrandbits(128), version=4)),
                        old["version"] if old else 0,
                        {"name": "Trip", "target_sen": sen, "account_id": rng.choice(accounts), "by_date": None,
                         "finished": rng.random() < 0.3}, TODAY)
    elif what == "answer":
        questions = merge.to_check(con)
        if questions:
            q = rng.choice(questions)
            merge.answer(con, q["key"], rng.choice(q["versions"])["id"] if q["type"] == "edited" else None)


@pytest.mark.parametrize("seed", range(ROUNDS))
def test_random_changes_always_end_in_the_same_records(seed, tmp_path, monkeypatch):
    rng = random.Random(seed)
    clock = {"at": datetime(2026, 12, 24, tzinfo=UTC), "off": timedelta(0)}

    def tick():
        clock["at"] += timedelta(seconds=1)
        return (clock["at"] + clock["off"]).isoformat(timespec="microseconds")

    monkeypatch.setattr(changes, "now", tick)

    def prepare(con):
        for name in ("A", "B"):
            records.add_account(con, name, "bank", 100_000, "2026-09-01", TODAY)

    with pair(tmp_path, prepare) as (one, two):
        sides = [Device(one, timedelta(0)), Device(two, timedelta(hours=rng.choice((-30, 0, 30))))]
        for _ in range(100):
            device = rng.choice(sides)
            clock["off"] = device.clock
            if rng.random() < 0.08:
                a, b = rng.sample(sides, 2)
                send(a, b)
                if rng.random() < 0.5:  # otherwise the connection broke halfway
                    send(b, a)
                continue
            device.con.execute("BEGIN")
            try:
                act(device, rng)
                device.con.execute("COMMIT")
            except UserError:
                device.con.execute("ROLLBACK")
        together(*sides)
        assert changes.seen(one) == changes.seen(two), "no change was lost"
        for con in (one, two):
            for month in ("2026-10", "2026-11", "2026-12"):
                s = reports.statement(con, month)
                assert s["change_sen"] == (s["net_sen"] + s["opening_sen"] + s["adjustment_sen"]
                                           + s["refund_timing_sen"])


def test_the_phones_cases_still_give_the_pcs_answers(tmp_path):
    """The phone is tested against cases.json. When a rule changes here, make_cases.py has to run again."""
    from tests.finance import make_cases

    cases = json.loads(make_cases.OUT.read_text(encoding="utf-8"))
    for n, case in enumerate(cases["merged"]):
        store = Store(tmp_path / str(n), MemoryKeyStore())
        store.adopt([changes.Change(**c) for c in case["changes"]])
        with store.read() as con:
            assert merge.fingerprint(con) == case["fingerprint"]
        web = make_cases.client(store)
        assert [make_cases.ask(web, "GET", q) for q in make_cases.QUESTIONS] == case["asked"]
