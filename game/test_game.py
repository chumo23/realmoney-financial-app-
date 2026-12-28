"""Tests of the game around the engine. One world is made once and copied, because making it takes about 20 seconds."""
import ast
import pickle
import random
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from fastapi.testclient import TestClient

from game import UserError, server, tries
from game.link import InboxError
from game.save import Saves, pack, unpack
from game.world import World

from real_inbox import Batch, Event  # noqa: E402  (found through game.link)

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def made():
    return pack(World(5, 380_000, 190_000, 40_000_000))


@pytest.fixture
def world(made):
    return unpack(made)


def same(a, b):
    a, b = a.view(), b.view()
    return a == b


def random_action(w, luck):
    e, v = w.e, w.view()["now"]
    on = [int(f) for f in np.flatnonzero(e.listed_companies())]
    pick = luck.choice(["trade", "trade", "sell", "split", "control", "shop", "home", "home sale", "keep", "bill", "income", "remove"])
    if pick == "trade":
        w.act("trade", company=luck.choice(on), number=luck.randint(1, 20_000))
    elif pick == "sell" and v["held"]:
        f = luck.choice(list(v["held"]))
        w.act("trade", company=f, number=-luck.randint(1, v["held"][f]))
    elif pick == "split":
        w.act("split")
    elif pick == "control":
        w.act("control", company=min(on, key=lambda f: e.control_price(f)[1]))
    elif pick == "shop" and v["shops"]:
        w.act("shop", company=v["shops"][0]["id"], price=luck.choice([None, 1.1, 1.4]), pay=luck.choice([None, 1.1]), staff=luck.choice([None, 4]), places=luck.choice([None, 6]), keep=luck.choice([0, 0.5]))
    elif pick == "home" and v["sale"]:
        w.act("home_buy", home=luck.choice(v["sale"])["k"], part=luck.randint(0, 100))
    elif pick == "home sale" and v["own"]:
        w.act("home_sell", home=v["own"][0]["k"])
    elif pick == "keep" and v["own"]:
        w.act("home_keep", home=v["own"][0]["k"])
    elif pick in ("bill", "income"):
        w.act("real", kind="expense" if pick == "bill" else "income", amount=luck.choice([5_000, 3_000_000, 60_000_000]))
    elif pick == "remove" and w.extras:
        w.act("real_remove", name=luck.choice(w.extras)[0])


@pytest.mark.parametrize("seed", range(4))
def test_random_play_balances_and_survives_saving(world, tmp_path, seed):
    """Eight years of random decisions. Accounts are checked by the engine after each one, and every month adds up."""
    luck, saves, refused = random.Random(seed), Saves(tmp_path), 0
    for m in range(96):
        for _ in range(3):
            before = world.e.player_worth()
            try:
                random_action(world, luck)
            except UserError as error:
                refused += 1
                assert str(error).endswith(".") and world.e.player_worth() == before
        world.act("play", months=1)
        b = world.last["bridge"]
        assert abs(b["was"] + sum(x for _, x in b["rows"]) - b["now"]) < 1e-6
        if m % 32 == 0:
            saves.write(world)
            copy, changed = saves.read()
            assert not changed and same(copy, world)
            world = copy
    assert refused < 200 and len(world.actions) > 100


def test_a_saved_game_goes_on_exactly_as_it_would_have(world, tmp_path):
    saves = Saves(tmp_path)
    world.act("split")
    saves.write(world)
    copy, _ = saves.read()
    for w in (world, copy):
        for _ in range(12):
            w.act("play", months=1)
    assert same(world, copy)


def test_the_same_seed_and_actions_give_the_same_game(world, made):
    other = unpack(made)
    for w in (world, other):
        w.act("split")
        w.act("play", months=12)
    assert same(world, other) and world.actions == other.actions


def test_a_real_bill_changes_no_virtual_result(world, made):
    other = unpack(made)
    for w in (world, other):
        w.act("split")
        if w is other:
            w.act("real", kind="expense", amount=90_000_000)
        for _ in range(24):
            w.act("play", months=1)
    assert world.view()["score"] == other.view()["score"] and world.e.assets() == other.e.assets()
    assert other.e.ledger.owed > 0
    with pytest.raises(UserError, match="still waiting"):
        other.act("split")


def test_removing_a_record_puts_the_money_back(world):
    cash = dict(world.e.ledger.balances)
    world.act("real", kind="expense", amount=500_000)
    world.act("real_remove", name="extra 1")
    assert {k: v for k, v in world.e.ledger.balances.items() if v} == {k: v for k, v in cash.items() if v} and world.spent == 0 and not world.extras
    with pytest.raises(UserError):
        world.act("real_remove", name="extra 1")


def test_a_skip_shows_everything_that_changed(world):
    world.act("split")
    world.act("play", months=12)
    b = world.last["bridge"]
    assert abs(b["was"] + sum(x for _, x in b["rows"]) - b["now"]) < 1e-6 and 1 <= world.last["months"] <= 12


@pytest.mark.parametrize("kind, names, business", [("cause", ["", "supply loss"], None), ("price", ["auto", "1.6"], 0)])
def test_tests_never_change_the_game(world, kind, names, business):
    if business is not None:
        on = np.flatnonzero(world.e.listed_companies())
        business = int(min(on, key=lambda f: world.e.control_price(f)[1]))
        world.act("control", company=business)
    before = pack(world)
    found = tries.run(pack(world.e), kind, names, business, (1, 2, 3), lambda part: None, lambda: False, copies=2, workers=2)
    assert pack(world) == before and set(found) == set(names)
    x = found[names[1]]
    assert x["copies"] == 2 and len(x["worth"][0]) == tries.AHEAD + 1


def test_copies_do_not_show_the_future(world):
    """No copy may follow the path the real game takes."""
    data = pack(world.e)
    runs = [tries.run_copy(data, "cause", "", None, (9, i))["shares"] for i in range(2)]
    start = world.e.market
    future = []
    for _ in range(tries.AHEAD):
        world.act("play", months=1)
        future.append(100 * (world.e.market / start - 1))
    assert not any(np.allclose(r[1:], future) for r in runs) and not np.allclose(*runs)


def test_a_dangerous_or_damaged_save_is_refused(world, tmp_path):
    class Bad:
        def __reduce__(self):
            return (print, ("this ran",))
    import capitalworld_sim.player  # noqa: F401
    with pytest.raises(pickle.UnpicklingError):
        unpack(pickle.dumps(Bad()))
    for name in (b"ccapitalworld_sim.player\nnp\n.", b"ccapitalworld_sim.player\nreplace\n.", b"\x80\x04\x8c\x17capitalworld_sim.player\x8c\x0cnp.ndarray.x\x93."):
        with pytest.raises(pickle.UnpicklingError):
            unpack(name)
    saves = Saves(tmp_path)
    saves.write(world)
    data = bytearray(saves.current.read_bytes())
    data[-100] ^= 1
    saves.current.write_bytes(data)
    with pytest.raises(UserError):
        saves.read()


def test_the_game_never_touches_the_finance_app():
    for path in set((ROOT / "game").glob("*.py")) - {Path(__file__).resolve()}:
        text = path.read_text(encoding="utf-8")
        for node in ast.walk(ast.parse(text)):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""] if isinstance(node, ast.ImportFrom) else []
            assert not any(n.split(".")[0] == "finance" for n in names)
        assert "CapitalWorld\\finance" not in text and "keyring" not in text


# --- the local service ---------------------------------------------------------------
@pytest.fixture
def client(world, tmp_path):
    Saves(tmp_path).write(world)
    app = server.create_app(tmp_path, "key", 5220)
    return TestClient(app, base_url="http://127.0.0.1:5220", headers={"x-session-token": "key"})


def test_only_this_pc_with_the_key(client):
    assert client.get("/api/game", headers={"x-session-token": "no"}).status_code == 401
    assert client.get("/api/game", headers={"host": "evil.example"}).status_code == 403
    assert client.post("/api/play", json={"revision": 0}, headers={"origin": "http://evil.example"}).status_code == 403
    r = client.get("/")
    assert r.status_code == 200 and "default-src 'self'" in r.headers["content-security-policy"]


def test_every_action_is_saved_and_old_screens_are_refused(client, tmp_path):
    game = client.get("/api/game").json()["game"]
    r = client.post("/api/split", json={"revision": game["revision"]})
    assert r.status_code == 200 and r.json()["text"].startswith("Split V ")
    assert client.post("/api/split", json={"revision": game["revision"]}).status_code == 409
    assert client.post("/api/play", json={"revision": 1, "months": 5}).status_code == 422
    assert client.post("/api/play", json={"revision": 1}).json()["game"]["played"] == 1
    assert Saves(tmp_path).read()[0].played == 1


def test_an_error_halfway_leaves_the_last_saved_game(client, monkeypatch):
    def broken(self, months):
        self._month()
        raise ArithmeticError("test")
    monkeypatch.setattr(World, "play", broken)
    assert client.post("/api/play", json={"revision": 0}).status_code == 500
    game = client.get("/api/game").json()["game"]
    assert game["played"] == 0 and game["revision"] == 0


def test_a_new_game_keeps_the_earlier_one(client, monkeypatch, made):
    fresh = unpack(made)
    fresh.seed = 77
    monkeypatch.setattr(server, "World", lambda *a: fresh)
    client.post("/api/new", json={})
    for _ in range(100):
        if client.get("/api/progress").json()["making"] is None:
            break
        time.sleep(0.05)
    assert client.get("/api/game").json()["game"]["seed"] == 77
    assert client.post("/api/swap").json()["game"]["seed"] == 5
    assert client.post("/api/swap").json()["game"]["seed"] == 77


def test_a_price_test_runs_beside_the_game(client, monkeypatch):
    monkeypatch.setattr(tries, "COPIES", 1)
    monkeypatch.setattr(tries, "AHEAD", 2)
    real = tries.run
    monkeypatch.setattr(tries, "run", lambda *a: real(*a, copies=1, workers=1))
    game = client.get("/api/game").json()["game"]
    f = min((f for f in range(100) if f not in game["now"]["off"]), key=lambda f: game["prices"][-1][f])
    client.post("/api/control", json={"revision": 0, "company": f}).raise_for_status()
    client.post("/api/test", json={"revision": 1, "kind": "price", "company": f}).raise_for_status()
    client.post("/api/play", json={"revision": 1}).raise_for_status()
    for _ in range(600):
        if client.get("/api/progress").json()["testing"] is None:
            break
        time.sleep(0.05)
    test = client.get("/api/game").json()["game"]["tests"][f"price {f}"]
    assert test["played"] == 0 and set(test["cases"]) == set(tries.PRICES)


# --- records from the finance app ---------------------------------------------------
class Shared:
    """Stands in for the inbox."""

    def __init__(self):
        self.feed, self.rows, self.broken = "a", [], False

    def add(self, name, version, kind, sen, refund_of=None):
        self.rows.append(SimpleNamespace(seq=len(self.rows) + 1, event_id=name, version=version, kind=kind, date="2026-12-01", amount_sen=sen, refund_of=refund_of))

    def __call__(self, after):
        if self.broken:
            raise InboxError("the inbox could not be read")
        return Batch(self.feed, "2026-12-01", [Event(**vars(x)) for x in self.rows if x.seq > after])


@pytest.fixture(scope="session")
def made_linked():
    return pack(World(5, 380_000, 190_000, 40_000_000, linked=True))


def test_shared_records_count_once_and_never_stop_the_game(made_linked, tmp_path):
    shared = Shared()
    Saves(tmp_path).write(unpack(made_linked))
    app = server.create_app(tmp_path, "key", 5220, shared)
    c = TestClient(app, base_url="http://127.0.0.1:5220", headers={"x-session-token": "key"})
    cash = lambda g: round(g["now"]["cash"] * 100)
    g = c.get("/api/game").json()["game"]
    assert cash(g) == 0 and g["real"]["linked"]                    # no made-up money
    for row in (("pay", 1, "income", 400_000), ("rent", 1, "expense", 150_000), ("back", 1, "refund", 20_000, "rent"), ("loan", 1, "loan_interest", 5_000)):
        shared.add(*row)
    g = c.get("/api/game").json()["game"]
    assert cash(g) == 265_000 == round(100 * (g["real"]["income"] - g["real"]["spent"]))
    assert cash(c.get("/api/game").json()["game"]) == 265_000       # once only
    g = c.post("/api/play", json={"revision": g["revision"]}).json()["game"]
    assert g["played"] == 1 and cash(g) == 265_000                  # a month in between brings no pay
    shared.add("pay", 2, "income", 300_000)
    shared.add("loan", 2, "deleted", 0)
    assert cash(c.get("/api/game").json()["game"]) == 170_000       # a correction and a deletion
    shared.broken = True
    state = c.get("/api/game").json()
    assert "could not be read" in state["waiting"] and cash(state["game"]) == 170_000
    shared.broken, shared.feed, shared.rows = False, "b", []
    shared.add("pay", 1, "income", 100_000)
    assert cash(c.get("/api/game").json()["game"]) == 270_000       # a new inbox keeps the effect of the old one
    again = server.create_app(tmp_path, "key", 5220, shared).state.table.state()["game"]
    assert cash(again) == 270_000 and again["real"]["received"] == 7
    assert c.post("/api/real", json={"revision": again["revision"], "kind": "income", "amount": 5}).status_code == 400


def test_a_new_world_uses_shared_records_only_when_there_are_some(tmp_path):
    shared = Shared()
    app = server.create_app(tmp_path, "key", 5220, shared, "http://127.0.0.1:5210")
    c = TestClient(app, base_url="http://127.0.0.1:5220", headers={"x-session-token": "key"})
    assert "frame-ancestors http://127.0.0.1:5210;" in c.get("/").headers["content-security-policy"]
    assert c.get("/api/game").json()["can_link"]
    shared.broken = True
    assert not c.get("/api/game").json()["can_link"]
    assert c.post("/api/new", json={"linked": True}).status_code == 409


def test_a_made_up_world_never_takes_shared_records(made, tmp_path):
    shared = Shared()
    shared.add("pay", 1, "income", 400_000)
    Saves(tmp_path).write(unpack(made))
    state = server.create_app(tmp_path, "key", 5220, shared).state.table.state()
    assert not state["linked"] and state["can_link"] and state["game"]["real"]["received"] == 0
