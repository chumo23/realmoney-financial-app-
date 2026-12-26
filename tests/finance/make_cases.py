"""Write finance_web/src/local/cases.json: questions and answers that the PC and the phone must agree on.

Run it after any change to the rules: python -m tests.finance.make_cases
"""

import itertools
import json
import random
import sys
import tempfile
import uuid
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from fastapi.testclient import TestClient

from finance import changes, merge
from finance.api import create_app
from finance.store import MemoryKeyStore, Store
from tests.finance import test_merge as pairs

OUT = Path(__file__).resolve().parents[2] / "finance_web" / "src" / "local" / "cases.json"
TODAY = date(2026, 12, 24)
QUESTIONS = [
    "setup", "entries?limit=500", "entries?text=B&limit=20", "entries?category=1&start=2026-11-01&end=2026-12-10",
    "entries?account=2&kind=expense&limit=5&offset=3", "months?year=2026", "statement?month=2026-10",
    "statement?month=2026-11", "statement?month=2026-12", "trends", "budgets?month=2026-11", "budgets?month=2026-12",
    "plans", "checks",
]


def client(store):
    app = create_app(store, "tok", 5210, today=lambda: TODAY)
    return TestClient(app, base_url="http://127.0.0.1:5210", headers={"X-Session-Token": "tok"})


def ask(web, method, path, body=None):
    answer = web.request(method, f"/api/{path}", json=body)
    return {"method": method, "path": path, "body": body, "status": answer.status_code, "answer": answer.json()}


def merged(seed, folder):
    """Two devices changed apart and brought together, then read by a third that starts from the whole list."""
    rng, clock = random.Random(seed), {"at": datetime(2026, 12, 24, tzinfo=UTC)}

    def tick():
        clock["at"] += timedelta(seconds=1)
        return clock["at"].isoformat(timespec="microseconds")

    changes.now = tick
    with pairs.pair(folder, lambda con: [pairs.records.add_account(con, n, "bank", 90_000, "2026-09-01", TODAY)
                                         for n in "AB"]) as (one, two):
        sides = [pairs.Device(one, clock), pairs.Device(two, clock)]
        for _ in range(130):
            device = rng.choice(sides)
            if rng.random() < 0.04:
                pairs.send(*rng.sample(sides, 2))
                continue
            device.con.execute("BEGIN")
            try:
                pairs.act(device, rng)
                device.con.execute("COMMIT")
            except pairs.UserError:
                device.con.execute("ROLLBACK")
        pairs.together(*sides)
        everything = merge.missing(one, {})
    reader = Store(folder / "reader", MemoryKeyStore())
    reader.adopt(everything)
    with reader.read() as con:
        print_ = merge.fingerprint(con)
    web = client(reader)
    return {"changes": [c._asdict() for c in everything], "fingerprint": print_,
            "asked": [ask(web, "GET", q) for q in QUESTIONS]}


def replay(seed, folder):
    """One device used through its service, refusals included."""
    store = Store(folder / "single", MemoryKeyStore())
    with store.read() as con:
        start = merge.missing(con, {})
    made = itertools.count(1)  # the phone's test counts up its IDs the same way
    with mock.patch("uuid.uuid4", lambda: uuid.UUID(int=(next(made) << 96) | 0x4000_8000_0000_0000_0000)):
        asked = use(client(store), random.Random(seed))
    return {"changes": [c._asdict() for c in start], "asked": asked}


def use(web, rng):
    asked = [ask(web, "POST", "accounts", {"name": n, "type": t, "opening_sen": s, "date": "2026-10-01"})
             for n, t, s in (("Bank", "bank", 500_000), ("Card", "card", -10_000), ("Pot", "savings", 90_000),
                             ("Loan", "loan", -300_000))]
    entries, planned, wanted = [], [], []

    def key():
        return str(uuid.UUID(int=rng.getrandbits(128), version=4))

    def fields(kind):
        return {"kind": kind, "date": (TODAY - timedelta(days=rng.randrange(-1, 90))).isoformat(),
                "amount_sen": rng.choice((0, 700, 2_500, 9_900)), "account_id": rng.randrange(1, 6),
                "to_account_id": rng.randrange(1, 5) if kind == "transfer" else None,
                "category_id": rng.choice((None, 1, 2, 12, 15, 16)), "fee_sen": rng.choice((0, 0, 100)),
                "refund_of": rng.choice(entries) if kind == "refund" and entries else None,
                "note": rng.choice(("", " Lunch ", "Café B"))}

    for _ in range(260):
        what = rng.choice(("add",) * 6 + ("edit",) * 5 + ("delete", "delete", "balance", "account", "rename", "category",
                          "hide", "budget", "plan", "plan", "replan", "pay", "pay", "pay", "skip", "unskip", "unplan",
                          "goal", "goal", "history", "again")
                          )
        kind = rng.choice(("income", "expense", "expense", "transfer", "refund"))
        due = (TODAY - timedelta(days=rng.randrange(-40, 30))).isoformat()
        if what == "add":
            entries.append(key())
            call = "POST", "entries", {**fields(kind), "entry_id": entries[-1]}
        elif what == "again":
            call = "POST", "entries", {**fields(kind), "entry_id": rng.choice(entries or [key()])}
        elif what == "edit":
            call = "PUT", f"entries/{rng.choice(entries or [key()])}", {**fields(kind), "version": rng.randrange(1, 3)}
        elif what == "delete":
            call = "DELETE", f"entries/{rng.choice(entries or [key()])}?version={rng.randrange(1, 3)}", None
        elif what == "balance":
            call = "POST", f"accounts/{rng.randrange(1, 5)}/balance", {"actual_sen": rng.choice((0, 5_000, -300))}
        elif what == "account":
            call = "POST", "accounts", {"name": rng.choice((" New ", "BANK", "x" * 61)), "type": "cash",
                                        "opening_sen": 100, "date": due}
        elif what == "rename":
            call = "PUT", f"accounts/{rng.randrange(1, 7)}", {"name": rng.choice(("Card", "Bank", "Wallet")),
                                                             "archived": rng.random() < 0.3}
        elif what == "category":
            call = "POST", "categories", {"name": rng.choice(("food", "Pets", "Other")), "kind": "income"}
        elif what == "hide":
            call = "PUT", f"categories/{rng.choice((1, 2, 14))}", {"name": rng.choice(("Food", "Meals")),
                                                                  "archived": rng.random() < 0.2}
        elif what == "budget":
            call = "PUT", f"budgets/{rng.choice((1, 2, 16))}", {"month": rng.choice(("2026-10", "2026-12")),
                                                               "limit_sen": rng.choice((None, 0, 60_000))}
        elif what in ("plan", "replan"):
            if what == "plan" or not planned:
                planned.append(key())
            body = {k: v for k, v in fields(rng.choice(("expense", "income", "transfer"))).items()
                    if k not in ("date", "refund_of", "note")}
            version = 0 if what == "plan" else rng.randrange(1, 3)
            call = "PUT", f"plans/{planned[-1] if not version else rng.choice(planned)}?version={version}", {
                **body, "name": rng.choice(("Rent", "bill")), "unit": rng.choice(("once", "week", "month", "year")),
                "step": rng.choice((1, 1, 2, 3)), "next": rng.choice((due, "2026-10-31", "2026-11-30")),
                "last": rng.choice((None, None, "2027-01-31"))}
        elif what in ("pay", "skip", "unskip", "unplan"):
            view = web.get("/api/plans").json()
            pick = rng.choice([*view["due"], *view["skipped"], {"plan_id": key(), "due": due}])
            item = f"plans/{pick['plan_id']}"
            if what == "pay":
                body = {k: v for k, v in fields(rng.choice(("expense", "income"))).items()}
                call = "POST", f"{item}/entries", {**body, "due": pick["due"]}
            elif what == "skip":
                call = "PUT", f"{item}/skip", {"due": pick["due"]}
            elif what == "unskip":
                call = "DELETE", f"{item}/skip?due={pick['due']}", None
            else:
                call = "DELETE", f"{item}?version=1", None
        elif what == "goal":
            version = rng.randrange(0, 3) if wanted else 0
            if not version:
                wanted.append(key())
            call = "PUT", f"goals/{rng.choice(wanted) if version else wanted[-1]}?version={version}", {
                "name": "Trip", "target_sen": rng.choice((50_000, 80_001)), "account_id": rng.randrange(1, 5),
                "by_date": rng.choice((None, "2027-06-30", due)), "finished": rng.random() < 0.2}
        else:
            call = "GET", f"entries/{rng.choice(entries or [key()])}/versions", None
        asked.append(ask(web, *call))
        if rng.random() < 0.06:
            asked.append(ask(web, "GET", rng.choice(QUESTIONS)))
    asked += [ask(web, "GET", q) for q in QUESTIONS]
    return asked


def main():
    cases = {"today": TODAY.isoformat(), "merged": [], "replayed": []}
    with tempfile.TemporaryDirectory() as folder:
        for seed in range(6):
            cases["merged"].append(merged(seed, Path(folder) / f"m{seed}"))
        for seed in range(4):
            cases["replayed"].append(replay(seed, Path(folder) / f"r{seed}"))
    OUT.write_text(json.dumps(cases, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    statuses = [a["status"] for r in cases["replayed"] for a in r["asked"]]
    print({s: statuses.count(s) for s in sorted(set(statuses))}, OUT.stat().st_size)


if __name__ == "__main__":
    main()
