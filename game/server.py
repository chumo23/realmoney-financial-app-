"""Local web service for the game. It answers only this PC, only with the session token, and logs no request data."""
import hmac
import logging
import mimetypes
import secrets
import threading
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from capitalworld_sim.player import PlayerEconomy
from game import UserError, tries
from game.link import InboxError
from game.save import Saves, pack
from game.world import World

log = logging.getLogger("game")
# Windows takes file types from the registry, where another program may have changed them.
for ending, kind in ((".js", "text/javascript"), (".css", "text/css"), (".svg", "image/svg+xml"), (".woff2", "font/woff2")):
    mimetypes.add_type(kind, ending)
HEADERS = {
    "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
    "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", "Cache-Control": "no-store",
}
WEB = Path(__file__).resolve().parent / "web"
MOST = 100_000_000                       # sen, for one made-up record
Company = Annotated[int, Field(strict=True, ge=0, le=9999)]
Money = Annotated[int, Field(strict=True, gt=0, le=MOST)]


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Act(Body):
    revision: int                        # what the player was looking at


class NewGame(Body):
    linked: bool = False                 # the finance app's shared records instead of made-up pay
    pay: Annotated[int, Field(strict=True, ge=0, le=MOST)] = 380_000
    bills: Annotated[int, Field(strict=True, ge=0, le=MOST)] = 190_000
    start: Annotated[int, Field(strict=True, ge=0, le=MOST)] = 0
    seed: Annotated[int, Field(strict=True, ge=0, lt=2 ** 32)] | None = None


class Play(Act):
    months: Literal[1, 12] = 1


class Trade(Act):
    company: Company
    number: Annotated[int, Field(strict=True, ge=-1_000_000, le=1_000_000)]


class Control(Act):
    company: Company


class Shop(Act):
    company: Company
    price: Annotated[float, Field(ge=0.8, le=3)] | None = None
    pay: Annotated[float, Field(ge=0.5, le=2)] | None = None
    staff: Annotated[int, Field(ge=1, le=50)] | None = None
    places: Annotated[int, Field(ge=1, le=50)] | None = None
    keep: Annotated[float, Field(ge=0, le=1)] = 0.0


class HomeBuy(Act):
    home: Company
    part: Annotated[int, Field(strict=True, ge=0, le=100)]


class Home(Act):
    home: Company


class Real(Act):
    kind: Literal["income", "expense"]
    amount: Money


class RealRemove(Act):
    name: Annotated[str, Field(max_length=30)]


class Test(Act):
    kind: Literal["cause", "price"]
    cause: Literal["dearer money", "supply loss", "bank loss", "wary investors", "money handed out", "faster ideas"] | None = None
    company: Company | None = None


class Table:
    """The one game in play. A lock keeps actions in order, and nothing changes without being saved."""

    def __init__(self, saves, inbox=None):
        """`inbox` reads the finance app's shared records after a sequence number, or is None for a game with made-up pay."""
        self.saves, self.lock, self.inbox, self.waiting = saves, threading.Lock(), inbox, None
        self.world, self.changed, self.problem = None, False, None
        self.making = self.testing = None      # progress from 0 to 1
        self.stopped = False
        self.failure = None
        self._open()

    def _open(self):
        self.world = self.problem = None
        try:
            found = self.saves.read()
        except UserError as error:
            self.problem = str(error)
        else:
            self.world, self.changed = found or (None, False)

    def _receive(self):
        """Take in new real records. Trouble with the inbox never stops the game."""
        if not self.inbox or not self.world or not self.world.linked or self.making is not None:
            return
        world, self.waiting = self.world, None
        try:
            batch = self.inbox(world.seq)
            if world.feed not in (None, batch.feed):
                batch = self.inbox(0)
            if world.receive(batch):
                self.saves.write(world)
        except InboxError as error:
            self.waiting = f"No new records: {error}."
        except ValueError:
            self.waiting = "A record from the finance app could not be used. Your game goes on without it."
            self._open()

    def _can_link(self):
        """Whether the owner shares records that a new world could use."""
        try:
            return bool(self.inbox) and bool(self.inbox(10 ** 15).feed)
        except InboxError:
            return False

    def state(self):
        with self.lock:
            self._receive()
            return {"making": self.making, "testing": self.testing, "problem": self.problem, "failure": self.failure, "changed": self.changed, "linked": bool(self.world and self.world.linked), "can_link": self._can_link(), "waiting": self.waiting,
                    "earlier": self.saves.earlier.exists(), "game": self.world.view() if self.world else None}

    def do(self, body, what, /, **with_what):
        with self.lock:
            world = self._current(body)
            try:
                text = world.act(what, **with_what)
                self.saves.write(world)
            except BaseException:
                self._open()                   # back to the last saved moment, so nothing is half done
                raise
        return {"text": text, **self.state()}

    def _current(self, body):
        if self.making is not None:
            raise UserError("A new world is being made.", 409)
        if self.world is None:
            raise UserError("Start a new game first.", 409)
        if body.revision != self.world.revision:
            raise UserError("The game has moved on since this screen was drawn. Look again, then decide.", 409)
        return self.world

    def new(self, body):
        with self.lock:
            if self.making is not None:
                raise UserError("A new world is already being made.", 409)
            if body.linked and not self._can_link():
                raise UserError("The finance app shares no records yet.", 409)
            self.making, self.failure, self.stopped = 0.0, None, True
        threading.Thread(target=self._make, args=(body,), daemon=True).start()

    def _make(self, body):
        def progress(part):
            self.making = part
        try:
            world = World(secrets.randbelow(2 ** 32) if body.seed is None else body.seed, body.pay, body.bills, body.start, progress, body.linked)
            with self.lock:
                self.saves.set_aside()
                self.saves.write(world)
                self.world, self.changed, self.problem, self.making = world, False, None, None
        except Exception as error:  # noqa: BLE001
            log.error("New world failed: %s", type(error).__name__)
            self.failure, self.making = "This world could not be made. Try again.", None

    def swap(self):
        with self.lock:
            if self.making is not None:
                raise UserError("A new world is being made.", 409)
            self.stopped = True
            self.saves.swap()
            self._open()

    def test(self, body):
        with self.lock:
            world = self._current(body)
            if self.testing is not None:
                raise UserError("A test is already running.", 409)
            if body.kind == "price":
                if body.company not in world.e.businesses:
                    raise UserError("You don't control this shop.")
                names, key = list(tries.PRICES), f"price {body.company}"
            else:
                if not body.cause:
                    raise UserError("Choose a cause to change.")
                names, key = ["", body.cause], body.cause
            data, played = pack(world.e), world.played
            self.testing, self.stopped, self.failure = 0.0, False, None
        threading.Thread(target=self._test, args=(world, data, body, names, key, played), daemon=True).start()

    def _test(self, world, data, body, names, key, played):
        def progress(part):
            self.testing = part
        found = None
        try:
            found = tries.run(data, body.kind, names, body.company, (world.seed, played, secrets.randbelow(2 ** 32)), progress, lambda: self.stopped)
        except Exception as error:  # noqa: BLE001
            log.error("Test failed: %s", type(error).__name__)
            self.failure = "The test stopped with an error. Your game is unchanged."
        with self.lock:
            self.testing = None
            # After an undone action the game is a fresh copy, so look it up again.
            if found and self.world and self.world.seed == world.seed:
                self.world.tests[key] = {"played": played, "cases": found}
                self.saves.write(self.world)


def create_app(folder, token, port, inbox=None, shown_by=None):
    table = Table(Saves(folder), inbox)
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.state.table = table
    host = f"127.0.0.1:{port}"
    headers = dict(HEADERS)
    if shown_by:                         # the finance app's own page, and no other
        headers["Content-Security-Policy"] = headers["Content-Security-Policy"].replace("frame-ancestors 'none'", f"frame-ancestors {shown_by}")

    @app.middleware("http")
    async def guard(request: Request, call_next):
        origin = request.headers.get("origin")
        if request.headers.get("host") != host or origin not in (None, f"http://{host}"):
            response = JSONResponse({"error": "Refused."}, 403)
        elif request.url.path.startswith("/api/") and not hmac.compare_digest(request.headers.get("x-session-token", "").encode(), token.encode()):
            response = JSONResponse({"error": "Open the game again from its shortcut."}, 401)
        else:
            try:
                response = await call_next(request)
            except Exception as error:  # noqa: BLE001
                log.error("Request failed: %s", type(error).__name__)
                response = JSONResponse({"error": "Something went wrong. The game is back at its last saved moment."}, 500)
        response.headers.update(headers)
        return response

    @app.exception_handler(UserError)
    def user_error(_: Request, error: UserError):
        return JSONResponse({"error": str(error)}, error.status)

    @app.exception_handler(RequestValidationError)
    def invalid(_: Request, __: RequestValidationError):
        return JSONResponse({"error": "Check the form. Something is missing or not valid."}, 422)

    @app.get("/api/game")
    def game():
        return table.state()

    @app.get("/api/progress")
    def progress():
        return {"making": table.making, "testing": table.testing, "failure": table.failure}

    @app.post("/api/new")
    def new(body: NewGame):
        table.new(body)

    @app.post("/api/swap")
    def swap():
        table.swap()
        return table.state()

    @app.post("/api/test")
    def test(body: Test):
        table.test(body)

    @app.post("/api/test/stop")
    def stop():
        table.stopped = True

    def action(path, kind, model):
        def handler(body: model):
            return table.do(body, kind, **body.model_dump(exclude={"revision"}))
        app.post(f"/api/{path}")(handler)

    for path, kind, model in (("play", "play", Play), ("trade", "trade", Trade), ("split", "split", Act), ("control", "control", Control), ("shop", "shop", Shop),
                              ("home/buy", "home_buy", HomeBuy), ("home/sell", "home_sell", Home), ("home/keep", "home_keep", Home), ("real", "real", Real),
                              ("real/remove", "real_remove", RealRemove)):
        action(path, kind, model)

    assert set(Test.model_fields["cause"].annotation.__args__[0].__args__) == set(PlayerEconomy.SCENARIOS)
    app.mount("/", StaticFiles(directory=WEB, html=True))
    return app
