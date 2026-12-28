"""Local web service. It answers only this PC, only with the session token, and logs no request data."""

import hmac
import logging
import mimetypes
import tempfile
from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import Annotated, Any, Literal

from fastapi import Depends, FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from finance import ledger, merge, plans, records, reports
from finance.errors import UserError
from finance.game_link import GameLink
from finance.phone import Phone
from finance.store import Store
from finance.window import Game, Windows

log = logging.getLogger("finance")
# Windows takes file types from the registry, where another program may have changed them.
for ending, kind in ((".js", "text/javascript"), (".css", "text/css"), (".svg", "image/svg+xml"),
                     (".woff2", "font/woff2")):
    mimetypes.add_type(kind, ending)
MAX_BACKUP = 500_000_000
HEADERS = {
    "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]
Month = Annotated[str, StringConstraints(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")]
Sen = Annotated[int, Field(strict=True, ge=-ledger.MAX_SEN, le=ledger.MAX_SEN)]
Key = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$")]


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")


class NewAccount(Body):
    name: Name
    type: Literal["cash", "bank", "ewallet", "card", "loan", "savings"]
    opening_sen: Sen
    date: str


class AccountChange(Body):
    name: Name
    archived: bool


class Balance(Body):
    actual_sen: Sen


class NewCategory(Body):
    name: Name
    kind: Literal["income", "expense"]


class CategoryChange(Body):
    name: Name
    archived: bool


class Limit(Body):
    month: Month
    limit_sen: Annotated[int, Field(strict=True, gt=0, le=ledger.MAX_SEN)] | None


class EntryFields(Body):
    date: str
    amount_sen: Sen
    account_id: int
    to_account_id: int | None = None
    category_id: int | None = None
    fee_sen: Sen = 0
    refund_of: str | None = None
    note: Annotated[str, StringConstraints(max_length=300)] = ""


class NewEntry(EntryFields):
    kind: Literal["income", "expense", "transfer", "refund"]
    entry_id: Key


class EntryChange(EntryFields):
    kind: Literal["income", "expense", "transfer", "refund", "opening"]
    version: int


class Plan(Body):
    name: Name
    kind: Literal["income", "expense", "transfer"]
    amount_sen: Sen
    account_id: int
    to_account_id: int | None = None
    category_id: int | None = None
    fee_sen: Sen = 0
    unit: Literal["once", "week", "month", "year"]
    step: Annotated[int, Field(strict=True, ge=1, le=12)] = 1
    next: str
    last: str | None = None


class Payment(EntryFields):
    kind: Literal["income", "expense", "transfer"]
    due: str


class Due(Body):
    due: str


class Goal(Body):
    name: Name
    target_sen: Annotated[int, Field(strict=True, gt=0, le=ledger.MAX_SEN)]
    account_id: int
    by_date: str | None = None
    finished: bool = False


class Answer(Body):
    key: Annotated[str, StringConstraints(max_length=500)]
    keep: str | None = None


class Decision(Body):
    allow: bool


class Share(Body):
    start: str


class Passphrase(Body):
    passphrase: Annotated[str, StringConstraints(max_length=1000)]


class Erase(Body):
    confirm: Literal["ERASE"]


def create_app(
    store: Store, token: str, port: int, web: Path | None = None, today: Callable[[], date] = date.today,
    phone: Phone | None = None, game: GameLink | None = None,
    played: Game | None = None, windows: Windows | None = None,
) -> FastAPI:
    link = phone or Phone(store)
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    host = f"127.0.0.1:{port}"
    headers = dict(HEADERS)
    if played:
        headers["Content-Security-Policy"] += f"; frame-src {played.origin}"

    @app.middleware("http")
    async def guard(request: Request, call_next: Any) -> Response:
        origin = request.headers.get("origin")
        if request.headers.get("host") != host or origin not in (None, f"http://{host}"):
            response: Response = JSONResponse({"error": "Refused."}, 403)
        elif request.url.path.startswith("/api/") and not hmac.compare_digest(
            request.headers.get("x-session-token", "").encode(), token.encode()
        ):
            response = JSONResponse({"error": "Open the app again from its shortcut."}, 401)
        else:
            try:
                response = await call_next(request)
            except Exception as error:  # noqa: BLE001
                # The type only: an error's text could hold an amount or a note.
                log.error("Request failed: %s", type(error).__name__)
                response = JSONResponse({"error": "Something went wrong. Nothing was saved."}, 500)
        response.headers.update(headers)
        return response

    @app.exception_handler(UserError)
    def user_error(_: Request, error: UserError) -> JSONResponse:
        return JSONResponse({"error": str(error)}, error.status)

    @app.exception_handler(RequestValidationError)
    def invalid(_: Request, __: RequestValidationError) -> JSONResponse:
        return JSONResponse({"error": "Check the form. Something is missing or not valid."}, 422)

    @app.get("/api/setup")
    def setup() -> dict[str, Any]:
        with store.read() as con:
            sums = ledger.balances(con)
            opened = {
                r["account_id"]: dict(r)
                for r in con.execute("SELECT * FROM current_entry WHERE kind = 'opening'")
            }
            accounts = [
                {**dict(a), "balance_sen": sums.get(a["id"], 0), "opening": opened.get(a["id"])}
                for a in con.execute("SELECT * FROM account ORDER BY id")
            ]
            categories = [dict(c) for c in con.execute("SELECT * FROM category ORDER BY id")]
        return {"today": today().isoformat(), "accounts": accounts, "categories": categories}

    @app.post("/api/accounts")
    def add_account(body: NewAccount) -> dict[str, int]:
        with store.write() as con:
            return {"id": records.add_account(con, body.name, body.type, body.opening_sen, body.date, today())}

    @app.put("/api/accounts/{account_id}")
    def change_account(account_id: int, body: AccountChange) -> None:
        with store.write() as con:
            records.change(con, "account", account_id, body.name, body.archived)

    @app.post("/api/accounts/{account_id}/balance")
    def set_balance(account_id: int, body: Balance) -> None:
        with store.write() as con:
            ledger.set_balance(con, account_id, body.actual_sen, today())

    @app.post("/api/categories")
    def add_category(body: NewCategory) -> None:
        with store.write() as con:
            records.add_category(con, body.name, body.kind)

    @app.put("/api/categories/{category_id}")
    def change_category(category_id: int, body: CategoryChange) -> None:
        with store.write() as con:
            records.change(con, "category", category_id, body.name, body.archived)

    @app.get("/api/entries")
    def list_entries(
        start: str = "", end: str = "9999", category: int | None = None, account: int | None = None,
        kind: str | None = None, text: str = "",
        limit: Annotated[int, Field(ge=1, le=500)] = 100, offset: Annotated[int, Field(ge=0)] = 0,
    ) -> dict[str, Any]:
        with store.read() as con:
            return reports.entries(
                con, start=start, end=end, category=category, account=account, kind=kind, text=text,
                limit=limit, offset=offset,
            )

    @app.post("/api/entries")
    def add_entry(body: NewEntry) -> None:
        with store.write() as con:
            ledger.add(con, body.model_dump(exclude={"entry_id"}), today(), body.entry_id)

    @app.put("/api/entries/{entry_id}")
    def change_entry(entry_id: str, body: EntryChange) -> None:
        with store.write() as con:
            ledger.edit(con, entry_id, body.version, body.model_dump(exclude={"version"}), today())

    @app.delete("/api/entries/{entry_id}")
    def delete_entry(entry_id: str, version: int) -> None:
        with store.write() as con:
            ledger.delete(con, entry_id, version)

    @app.get("/api/entries/{entry_id}/versions")
    def versions(entry_id: str) -> list[dict[str, Any]]:
        with store.read() as con:
            return merge.history(con, entry_id)

    @app.get("/api/months")
    def months(year: Annotated[int, Field(ge=1950, le=9998)]) -> list[dict[str, Any]]:
        with store.read() as con:
            return reports.months(con, year)

    @app.get("/api/statement")
    def statement(month: Month) -> dict[str, Any]:
        with store.read() as con:
            return reports.statement(con, month)

    @app.get("/api/trends")
    def trends() -> dict[str, Any]:
        with store.read() as con:
            return reports.trends(con, today())

    @app.get("/api/budgets")
    def budgets(month: Month) -> list[dict[str, Any]]:
        with store.read() as con:
            return reports.budgets(con, month)

    @app.put("/api/budgets/{category_id}")
    def set_budget(category_id: int, body: Limit) -> None:
        with store.write() as con:
            records.set_limit(con, category_id, body.month, body.limit_sen)

    @app.get("/api/plans")
    def list_plans() -> dict[str, Any]:
        with store.read() as con:
            return plans.overview(con, today())

    @app.put("/api/plans/{plan_id}")
    def save_plan(plan_id: Key, body: Plan, version: int = 0) -> None:
        """Version 0 adds a plan. Sending the same new plan twice adds it once."""
        with store.write() as con:
            plans.save_plan(con, plan_id, version, body.model_dump(), today())

    @app.delete("/api/plans/{plan_id}")
    def stop_plan(plan_id: Key, version: int) -> None:
        with store.write() as con:
            plans.remove(con, "plan", plan_id, version)

    @app.post("/api/plans/{plan_id}/entries")
    def record_payment(plan_id: Key, body: Payment) -> None:
        with store.write() as con:
            plans.record(con, plan_id, body.due, body.model_dump(exclude={"due"}), today())

    @app.put("/api/plans/{plan_id}/skip")
    def skip(plan_id: Key, body: Due) -> None:
        with store.write() as con:
            plans.skip(con, plan_id, body.due)

    @app.delete("/api/plans/{plan_id}/skip")
    def unskip(plan_id: Key, due: str) -> None:
        with store.write() as con:
            plans.unskip(con, plan_id, due)

    @app.put("/api/goals/{goal_id}")
    def save_goal(goal_id: Key, body: Goal, version: int = 0) -> None:
        with store.write() as con:
            plans.save_goal(con, goal_id, version, body.model_dump(), today())

    @app.delete("/api/goals/{goal_id}")
    def remove_goal(goal_id: Key, version: int) -> None:
        with store.write() as con:
            plans.remove(con, "goal", goal_id, version)

    @app.get("/api/checks")
    def checks() -> list[dict[str, Any]]:
        with store.read() as con:
            return merge.to_check(con)

    @app.post("/api/checks")
    def answer(body: Answer) -> None:
        with store.write() as con:
            merge.answer(con, body.key, body.keep)

    @app.get("/api/phone")
    def phone_status() -> dict[str, Any]:
        return link.status()

    @app.post("/api/phone/offer")
    def pair_phone() -> None:
        link.start_pairing()

    @app.delete("/api/phone/offer")
    def stop_pairing() -> None:
        link.cancel()

    @app.post("/api/phone/decide")
    def decide(body: Decision) -> None:
        link.decide(body.allow)

    @app.delete("/api/phone")
    def remove_phone() -> None:
        link.remove()

    @app.get("/api/game")
    def game_status(start: str = "") -> dict[str, Any] | None:
        """Nothing when this copy of the app has no link."""
        return game.status(start or today().replace(day=1).isoformat()) if game else None

    @app.put("/api/game")
    def share(body: Share) -> None:
        if game is None:
            raise UserError("The virtual economy is not available here.", 404)
        with link.lock:
            game.turn_on(body.start, today())

    @app.delete("/api/game")
    def stop_sharing() -> None:
        if game:
            with link.lock:
                game.turn_off()

    @app.get("/api/play")
    def play_status() -> dict[str, Any] | None:
        """Where the game's own program can be shown from, or nothing when it is not installed."""
        return played.status() if played else None

    @app.post("/api/play")
    def start_game() -> None:
        if played:
            played.start()

    @app.get("/api/open")
    async def hold_open(request: Request) -> StreamingResponse:
        """Held by every open page, so that the app can stop when the last one closes."""
        return StreamingResponse((windows or Windows()).hold(request.is_disconnected), media_type="text/plain")

    @app.post("/api/backup")
    def backup(body: Passphrase) -> Response:
        with tempfile.TemporaryDirectory(dir=store.folder) as folder:
            target = Path(folder) / "backup.db"
            store.backup(target, body.passphrase)
            return Response(target.read_bytes(), media_type="application/octet-stream")

    async def upload(request: Request) -> bytes:
        parts, size = [], 0
        async for part in request.stream():
            size += len(part)
            if size > MAX_BACKUP:
                raise UserError("That file is too large to be a backup.", 413)
            parts.append(part)
        return b"".join(parts)

    @app.post("/api/restore")
    def restore(data: Annotated[bytes, Depends(upload)]) -> None:
        """The body is the passphrase length (4 bytes), the passphrase, then the backup file."""
        length = int.from_bytes(data[:4], "big")
        try:
            passphrase = data[4 : 4 + length].decode()
        except UnicodeDecodeError:
            raise UserError("Choose a backup file.") from None
        content = data[4 + length :]
        if not content or not passphrase:
            raise UserError("Choose a backup file and enter its passphrase.")
        with tempfile.TemporaryDirectory(dir=store.folder) as folder:
            source = Path(folder) / "upload.db"
            source.write_bytes(content)
            with link.lock:  # a sync under way finishes first
                store.restore(source, passphrase)
        link.cancel()  # a phone would bring the replaced records straight back, so it has to be paired again

    @app.post("/api/erase")
    def erase(_: Erase) -> None:
        with link.lock:
            store.erase()
            if game:
                game.forget()
        link.cancel()

    if web is not None:
        app.mount("/", StaticFiles(directory=web, html=True))
    return app
