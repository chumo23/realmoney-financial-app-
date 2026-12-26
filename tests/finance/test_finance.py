"""Made-up data only."""

import shutil
import subprocess
import sys
import uuid
from datetime import date, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from finance import ledger, reports
from finance.api import create_app
from finance.demo import fill
from finance.errors import UserError
from finance.store import MemoryKeyStore, Store, set_aside, sql

TODAY = date(2026, 12, 24)
PASSPHRASE = "three made-up words"


@pytest.fixture
def store(tmp_path):
    return Store(tmp_path / "data", MemoryKeyStore())


@pytest.fixture
def client(store):
    app = create_app(store, "tok", 5210, today=lambda: TODAY)
    return TestClient(app, base_url="http://127.0.0.1:5210", headers={"X-Session-Token": "tok"})


class Book:
    """Short names for building records in tests."""

    def __init__(self, con):
        self.con = con
        self.categories = {(r["kind"], r["name"]): r["id"] for r in con.execute("SELECT * FROM category")}

    def account(self, name, kind="bank", opening=0, start="2026-01-01"):
        key = self.con.execute("INSERT INTO account (name, type) VALUES (?, ?)", (name, kind)).lastrowid
        self.add("opening", opening, key, start)
        return key

    def add(self, kind, sen, account, when="2026-12-01", category=None, **more):
        side = "income" if kind == "income" else "expense"
        return ledger.add(self.con, {"kind": kind, "amount_sen": sen, "account_id": account, "date": when,
                                     "category_id": self.categories.get((side, category)), **more}, TODAY)

    def version(self, key):
        entry = ledger.current(self.con, key)
        assert entry is not None
        return entry["version"]

    def edit(self, key, **change):
        ledger.edit(self.con, key, self.version(key), change, TODAY)

    def delete(self, key):
        ledger.delete(self.con, key, self.version(key))

    def balance(self, account):
        return ledger.balances(self.con).get(account, 0)

    def spent(self, name, month="2026-12"):
        return next(b["spent_sen"] for b in reports.budgets(self.con, month) if b["name"] == name)


@pytest.fixture
def book(store):
    with store.write() as con:
        yield Book(con)
        ledger.verify(con)


# Every row of the plan's recording table.

def test_salary_is_income_and_not_a_budget_item(book):
    bank = book.account("A")
    book.add("income", 380_000, bank, category="Salary")
    assert book.balance(bank) == 380_000
    assert sum(b["spent_sen"] for b in reports.budgets(book.con, "2026-12")) == 0


def test_card_purchase_counts_on_the_day_and_paying_the_bill_does_not_count_again(book):
    bank, card = book.account("A", opening=100_000), book.account("C", "card")
    book.add("expense", 1_500, card, category="Food")
    assert (book.balance(card), book.spent("Food")) == (-1_500, 1_500)
    book.add("transfer", 1_500, bank, to_account_id=card)
    assert (book.balance(card), book.balance(bank), book.spent("Food")) == (0, 98_500, 1_500)
    assert reports.months(book.con, 2026)[11]["spent_sen"] == 1_500


def test_wallet_top_up_is_only_a_move(book):
    bank, wallet = book.account("A", opening=10_000), book.account("W", "ewallet")
    book.add("transfer", 5_000, bank, to_account_id=wallet)
    assert (book.balance(bank), book.balance(wallet)) == (5_000, 5_000)
    assert reports.months(book.con, 2026)[11]["spent_sen"] == 0


def test_loan_instalment_splits_principal_and_interest(book):
    bank, loan = book.account("A", opening=100_000), book.account("L", "loan", -500_000)
    book.add("transfer", 50_000, bank, category="Loan interest", to_account_id=loan, fee_sen=12_000)
    assert (book.balance(bank), book.balance(loan)) == (50_000, -462_000)
    assert book.spent("Loan interest") == 12_000


def test_savings_deposit_counts_only_the_fee(book):
    bank, shares = book.account("A", opening=100_000), book.account("S", "savings")
    book.add("transfer", 50_000, bank, category="Fees", to_account_id=shares, fee_sen=500)
    assert (book.balance(shares), book.spent("Fees")) == (49_500, 500)


def test_refund_lowers_the_original_expense_in_its_own_month(book):
    bank = book.account("A", opening=100_000)
    shoes = book.add("expense", 20_000, bank, "2026-11-28", "Shopping")
    book.add("refund", 5_000, bank, "2026-12-03", refund_of=shoes)
    assert book.balance(bank) == 85_000
    assert (book.spent("Shopping", "2026-11"), book.spent("Shopping")) == (15_000, 0)


def test_opening_balance_and_adjustment_are_not_income_or_spending(book):
    bank = book.account("A", opening=100_000, start="2026-12-01")
    ledger.set_balance(book.con, bank, 90_000, TODAY)
    assert book.balance(bank) == 90_000
    assert reports.months(book.con, 2026)[11] == {"month": "2026-12", "income_sen": 0, "spent_sen": 0}


def check_statement(con, month):
    """The statement agrees with the year table and explains every change in the balances."""
    s = reports.statement(con, month)
    row = reports.months(con, int(month[:4]))[int(month[5:]) - 1]
    assert (s["income_sen"], s["spent_sen"]) == (row["income_sen"], row["spent_sen"])
    assert s["net_sen"] == s["income_sen"] - s["spent_sen"]
    assert s["change_sen"] == sum(a["end_sen"] - a["start_sen"] for a in s["accounts"])
    assert s["change_sen"] == s["net_sen"] + s["opening_sen"] + s["adjustment_sen"] + s["refund_timing_sen"]
    return s


def test_monthly_statement_by_hand(book):
    bank = book.account("A", opening=100_000, start="2026-11-01")
    loan = book.account("L", "loan", -50_000, start="2026-11-01")
    shoes = book.add("expense", 20_000, bank, "2026-11-28", "Shopping")
    book.add("income", 380_000, bank, "2026-12-01", "Salary")
    book.add("expense", 30_000, bank, "2026-12-02", "Food")
    book.add("transfer", 10_000, bank, "2026-12-03", "Loan interest", to_account_id=loan, fee_sen=2_000)
    book.add("refund", 5_000, bank, "2026-12-04", refund_of=shoes)
    ledger.set_balance(book.con, bank, 424_000, TODAY)
    s = check_statement(book.con, "2026-12")
    assert s["income"] == [{"name": "Salary", "sen": 380_000}]
    assert s["spending"] == [{"name": "Food", "sen": 30_000}, {"name": "Loan interest", "sen": 2_000}]
    assert (s["net_sen"], s["refund_timing_sen"], s["adjustment_sen"]) == (348_000, 5_000, -1_000)
    assert [(a["start_sen"], a["end_sen"]) for a in s["accounts"]] == [(80_000, 424_000), (-50_000, -42_000)]
    november = check_statement(book.con, "2026-11")
    assert (november["net_sen"], november["opening_sen"]) == (-15_000, 50_000)


# Corrections

def check_trends(con):
    """The daily lines end on the real balances, and the daily spending adds up to the month's."""
    t = reports.trends(con, TODAY)
    now = ledger.balances(con)
    assert {key: line[-1] for key, line in t["balances"].items()} == {key: now.get(key, 0) for key in t["balances"]}
    assert sum(t["spent"].values()) == reports.statement(con, TODAY.isoformat()[:7])["spent_sen"]
    for month in ("2026-09", "2026-10", "2026-11"):
        ends = {a["id"]: a["end_sen"] for a in reports.statement(con, month)["accounts"]}
        after = date(2026, int(month[5:]) + 1, 1) - date.fromisoformat(t["first"])
        if after.days > 0:
            assert {k: line[after.days - 1] for k, line in t["balances"].items() if line[after.days - 1]} == {
                k: v for k, v in ends.items() if v}
    return t


def test_daily_balances_and_spending_by_hand(book):
    bank = book.account("Bank", opening=100_000, start="2026-11-28")
    card = book.account("Card", "card", start="2026-12-01")
    shoes = book.add("expense", 9_000, card, "2026-12-02", "Shopping")
    book.add("refund", 2_000, card, "2026-12-04", refund_of=shoes, category="Shopping")
    book.add("transfer", 5_000, bank, "2026-12-03", "Fees", to_account_id=card, fee_sen=100)
    t = check_trends(book.con)
    assert t["first"] == "2026-11-28"
    assert t["balances"][bank][:7] == [100_000] * 5 + [95_000] * 2
    assert t["balances"][card][:7] == [0, 0, 0, 0, -9_000, -4_100, -2_100]
    assert t["spent"] == {"2026-12-02": 7_000, "2026-12-03": 100}


def test_edit_and_delete_reverse_and_keep_history(book):
    bank, cash = book.account("A", opening=100_000), book.account("B", "cash")
    lunch = book.add("expense", 1_500, bank, category="Food")
    book.edit(lunch, amount_sen=1_800, account_id=cash)
    assert (book.balance(bank), book.balance(cash), book.spent("Food")) == (100_000, -1_800, 1_800)
    book.delete(lunch)
    assert (book.balance(cash), book.spent("Food")) == (0, 0)
    rows = book.con.execute("SELECT version, deleted, amount_sen FROM entry_version WHERE entry_id = ?", (lunch,))
    assert [tuple(r) for r in rows] == [(1, 0, 1_500), (2, 0, 1_800), (3, 1, 1_800)]


def test_an_edit_without_changes_records_nothing(book):
    lunch = book.add("expense", 1_500, book.account("A"), category="Food")
    book.edit(lunch, amount_sen=1_500)
    assert book.version(lunch) == 1


def test_refund_rules(book):
    bank = book.account("A")
    shoes = book.add("expense", 20_000, bank, category="Shopping")
    refund = book.add("refund", 15_000, bank, "2026-12-02", refund_of=shoes)
    with pytest.raises(UserError):
        book.add("refund", 5_001, bank, "2026-12-02", refund_of=shoes)
    with pytest.raises(UserError):
        book.add("refund", 1, bank, "2026-11-30", refund_of=shoes)
    with pytest.raises(UserError):
        book.add("refund", 1, bank, "2026-12-02", refund_of=refund)
    for change in ({"amount_sen": 14_999}, {"kind": "income", "category_id": book.categories["income", "Gifts"]},
                   {"date": "2026-12-03"}):
        with pytest.raises(UserError):
            book.edit(shoes, **change)
    with pytest.raises(UserError):
        book.delete(shoes)
    book.edit(shoes, category_id=book.categories["expense", "Health"])
    assert (book.spent("Shopping"), book.spent("Health")) == (0, 5_000)
    book.delete(refund)
    book.delete(shoes)
    assert book.balance(bank) == 0


def test_entries_before_the_opening_balance_are_refused(book):
    bank = book.account("A", opening=100_000, start="2026-12-01")
    with pytest.raises(UserError):
        book.add("expense", 100, bank, "2026-11-30", "Food")
    book.add("expense", 100, bank, "2026-12-01", "Food")
    opening = book.con.execute("SELECT entry_id FROM current_entry WHERE kind = 'opening'").fetchone()[0]
    with pytest.raises(UserError):
        book.edit(opening, date="2026-12-02")
    book.edit(opening, date="2026-11-01", amount_sen=50_000)
    assert book.balance(bank) == 49_900


@pytest.mark.parametrize("bad", [
    {"amount_sen": 0}, {"amount_sen": -5}, {"amount_sen": 1.5}, {"amount_sen": True}, {"amount_sen": 10**13},
    {"date": "2026-12-25"}, {"date": "2026-02-30"}, {"category_id": None}, {"account_id": 99},
])
def test_bad_entries_are_refused(book, bad):
    bank = book.account("A")
    good = {"kind": "expense", "date": "2026-12-01", "amount_sen": 100, "account_id": bank,
            "category_id": book.categories["expense", "Food"]}
    with pytest.raises(UserError):
        ledger.add(book.con, {**good, **bad}, TODAY)


def test_history_cannot_be_changed_even_by_direct_sql(book):
    book.add("expense", 100, book.account("A"), category="Food")
    for statement in ("UPDATE posting SET amount_sen = 1", "DELETE FROM posting", "DELETE FROM entry_version",
                      "UPDATE entry_version SET amount_sen = 1", "DELETE FROM journal"):
        with pytest.raises(sql.DatabaseError, match="append-only"):
            book.con.execute(statement)


def test_budget_limit_carries_forward_until_changed(client):
    food = next(c["id"] for c in client.get("/api/setup").json()["categories"] if c["name"] == "Food")

    def limit(month):
        return next(b["limit_sen"] for b in client.get(f"/api/budgets?month={month}").json() if b["id"] == food)

    client.put(f"/api/budgets/{food}", json={"month": "2026-10", "limit_sen": 60_000})
    client.put(f"/api/budgets/{food}", json={"month": "2026-12", "limit_sen": None})
    assert [limit(m) for m in ("2026-09", "2026-10", "2026-11", "2026-12")] == [None, 60_000, 60_000, None]


# Thousands of generated entries

ACTION = st.tuples(
    st.sampled_from(["income", "expense", "transfer", "refund", "edit", "delete", "adjust"]),
    st.integers(1, 500_000), st.integers(0, 5), st.integers(0, 5), st.integers(0, 500), st.integers(0, 330),
)


@settings(max_examples=60, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(st.lists(ACTION, min_size=20, max_size=80))
def test_generated_entries_always_balance(store, actions):
    with store.read() as con:
        con.execute("BEGIN")
        book = Book(con)
        kinds = ["cash", "bank", "ewallet", "card", "loan", "savings"]
        accounts = [book.account(k, k, 1_000 * i) for i, k in enumerate(kinds)]
        keys, model = [], {}  # model: what each living entry does to each account, kept separately

        def effect(e):
            a, b, sen = e["account_id"], e["to_account_id"], e["amount_sen"]
            if e["kind"] == "transfer":
                return [(a, -sen), (b, sen - e["fee_sen"])]
            return [(a, -sen if e["kind"] == "expense" else sen)]

        for action, sen, i, j, pick, day in actions:
            when = (date(2026, 1, 1) + timedelta(days=day)).isoformat()
            chosen = keys[pick % len(keys)] if keys else None
            try:
                if action in ("income", "expense"):
                    keys.append(book.add(action, sen, accounts[i], when, "Salary" if action == "income" else "Food"))
                elif action == "transfer":
                    keys.append(book.add(action, sen, accounts[i], when, "Fees", to_account_id=accounts[j],
                                         fee_sen=pick))
                elif action == "refund" and chosen:
                    keys.append(book.add(action, sen, accounts[i], when, refund_of=chosen))
                elif action == "edit" and chosen in model:
                    book.edit(chosen, amount_sen=sen, date=when)
                elif action == "delete" and chosen in model:
                    book.delete(chosen)
                    del model[chosen]
                elif action == "adjust":
                    ledger.set_balance(con, accounts[i], sen, TODAY)
                    assert book.balance(accounts[i]) == sen
            except UserError:
                pass
            for r in con.execute("SELECT * FROM current_entry"):
                model[r["entry_id"]] = effect(dict(r))
        expected = {a: 0 for a in accounts}
        for lines in model.values():
            for account, sen in lines:
                expected[account] += sen
        assert {a: book.balance(a) for a in accounts} == expected
        ledger.verify(con)
        for month in range(1, 12):
            check_statement(con, f"2026-{month:02}")
        last = check_statement(con, "2026-12")
        check_trends(con)
        assert {a["id"]: a["end_sen"] for a in last["accounts"] if a["end_sen"]} == {
            a: sen for a, sen in expected.items() if sen
        }
        con.execute("ROLLBACK")


# Encryption, backup, restore, erase

def dump(store):
    with store.read() as con:
        return {t: [tuple(r) for r in con.execute(f"SELECT * FROM {t}")]
                for t in ("account", "category", "budget", "entry_version", "journal", "posting")}


def test_file_is_encrypted_and_a_wrong_or_missing_key_is_refused(tmp_path):
    keys = MemoryKeyStore()
    store = Store(tmp_path, keys)
    fill(store, TODAY)
    content = store.path.read_bytes()
    assert not content.startswith(b"SQLite format 3") and b"Study loan" not in content
    keys.set("0" * 64)
    with pytest.raises(UserError):
        Store(tmp_path, keys)
    keys.key = None
    with pytest.raises(UserError):
        Store(tmp_path, keys)
    assert keys.get() is None, "a missing key must never be replaced while records exist"
    assert store.path.read_bytes() == content
    set_aside(tmp_path)
    assert dump(Store(tmp_path, keys))["account"] == []
    assert [p.read_bytes() for p in tmp_path.glob("ledger-unreadable-*.db")] == [content]


def test_backup_restores_identical_records_on_another_pc(store, tmp_path):
    fill(store, TODAY)
    copy = tmp_path / "copy.db"
    store.backup(copy, PASSPHRASE)
    assert not copy.read_bytes().startswith(b"SQLite format 3") and b"Study loan" not in copy.read_bytes()
    other = Store(tmp_path / "other", MemoryKeyStore())
    other.restore(copy, PASSPHRASE)
    assert dump(other) == dump(store)
    with other.write() as con:
        with pytest.raises(sql.DatabaseError):
            con.execute("DELETE FROM posting")
        con.execute("INSERT INTO account (name, type) VALUES ('x', 'cash')")


def test_a_failed_restore_changes_nothing(store, tmp_path):
    fill(store, TODAY)
    copy, before = tmp_path / "copy.db", dump(store)
    store.backup(copy, PASSPHRASE)
    with pytest.raises(UserError):
        store.restore(copy, "a different passphrase")
    good = copy.read_bytes()
    copy.write_bytes(good[: len(good) // 2] + bytes(4096) + good[len(good) // 2 + 4096 :])
    with pytest.raises(UserError):
        store.restore(copy, PASSPHRASE)
    copy.write_bytes(b"not a database" * 1000)
    with pytest.raises(UserError):
        store.restore(copy, PASSPHRASE)
    assert dump(store) == before
    assert not (store.folder / "ledger-new.db").exists()


def test_tampered_backup_is_refused(store, tmp_path):
    fill(store, TODAY)
    copy = tmp_path / "copy.db"
    store.backup(copy, PASSPHRASE)
    con = sql.connect(str(copy))
    con.execute(f"PRAGMA key = '{PASSPHRASE}'")
    con.execute("UPDATE posting SET amount_sen = amount_sen * 2")
    con.commit()
    con.close()
    with pytest.raises(UserError, match="damaged"):
        store.restore(copy, PASSPHRASE)


def test_erase_leaves_an_empty_app_and_a_new_key(store):
    fill(store, TODAY)
    old = store._keys.get()
    store.erase()
    assert store._keys.get() != old
    records = dump(store)
    assert records["account"] == records["entry_version"] == [] and records["category"]


# The local service

def test_service_refuses_other_callers(client):
    assert client.get("/api/setup").status_code == 200
    assert client.get("/api/setup", headers={"X-Session-Token": "wrong"}).status_code == 401
    assert client.get("/api/setup", headers={"Host": "evil.example"}).status_code == 403
    assert client.get("/api/setup", headers={"Origin": "https://evil.example"}).status_code == 403


def test_same_form_twice_saves_once_and_stale_edits_are_refused(client):
    account = client.post("/api/accounts", json={"name": "A", "type": "bank", "opening_sen": 10_000,
                                                  "date": "2026-12-01"}).json()["id"]
    food = next(c["id"] for c in client.get("/api/setup").json()["categories"] if c["name"] == "Food")
    entry = {"kind": "expense", "date": "2026-12-02", "amount_sen": 500, "account_id": account,
             "category_id": food, "note": "Tea"}
    key = str(uuid.uuid4())
    for _ in range(2):
        assert client.post("/api/entries", json={**entry, "entry_id": key}).status_code == 200
    assert client.get("/api/setup").json()["accounts"][0]["balance_sen"] == 9_500
    assert client.put(f"/api/entries/{key}", json={**entry, "amount_sen": 600, "version": 1}).status_code == 200
    assert client.put(f"/api/entries/{key}", json={**entry, "amount_sen": 700, "version": 1}).status_code == 409
    assert client.put(f"/api/accounts/{account}", json={"name": "A", "archived": True}).status_code == 400
    assert client.get("/api/entries?text=tea").json()["spent_sen"] == 600
    assert client.get("/api/entries?text=%25").json()["count"] == 0


def test_failures_are_logged_without_contents(client, monkeypatch, caplog):
    def broken(*_, **__):
        raise RuntimeError("secret note RM 123.45")

    monkeypatch.setattr(reports, "months", broken)
    answer = client.get("/api/months?year=2026")
    assert answer.status_code == 500
    assert "123.45" not in caplog.text + answer.text


def test_backup_and_restore_through_the_service(client, store):
    fill(store, TODAY)
    before = dump(store)
    data = client.post("/api/backup", json={"passphrase": PASSPHRASE}).content
    client.post("/api/erase", json={"confirm": "ERASE"})
    assert dump(store) != before
    secret = PASSPHRASE.encode()
    assert client.post("/api/restore", content=len(secret).to_bytes(4, "big") + secret + data).status_code == 200
    assert dump(store) == before
    assert client.post("/api/backup", json={"passphrase": "short"}).status_code == 400


# Keeping the two worlds apart

ROOT = Path(__file__).resolve().parents[2]


def test_nothing_outside_the_app_imports_it():
    skip = {".venv", "node_modules", "finance", ".git"}
    for path in ROOT.rglob("*.py"):
        parts = path.relative_to(ROOT).parts
        if skip & set(parts) or parts[0].startswith("."):
            continue
        text = path.read_text(encoding="utf-8")
        assert "import finance" not in text and "from finance" not in text, path


def test_app_uses_no_network_library():
    code = "import sys, finance.api, finance.__main__; print([m for m in sys.modules if m in ('httpx', 'requests')])"
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "[]"


def test_demo_data_is_valid_on_any_day(tmp_path):
    for n, day in enumerate((date(2026, 12, 24), date(2027, 3, 1), date(2028, 2, 29), date(2027, 1, 31))):
        store = Store(tmp_path / str(n), MemoryKeyStore())
        fill(store, day)
        with store.read() as con:
            ledger.verify(con)
    shutil.rmtree(tmp_path)
