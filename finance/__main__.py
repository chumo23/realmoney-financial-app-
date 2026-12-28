"""Start the app: `python -m finance`. Use `--demo` for made-up data that disappears afterwards."""

import argparse
import os
import secrets
import socket
import sys
import tempfile
import threading
import webbrowser
from pathlib import Path

import uvicorn

from finance.api import create_app
from finance.demo import fill
from finance.errors import UserError
from finance.game_link import GameLink, PracticeKeyStore
from finance.phone import Phone
from finance.store import MemoryKeyStore, Store, WindowsKeyStore, set_aside

PROJECT = Path(__file__).resolve().parent.parent
WEB = PROJECT / "finance_web" / "dist"
PORT = 5210
SESSION = "current-session"


def real_folder() -> Path:
    base = os.environ.get("LOCALAPPDATA")
    if not base:
        raise UserError("Real records are only supported on Windows. Use --demo here.")
    folder = Path(base) / "CapitalWorld" / "finance"
    if folder.resolve().is_relative_to(PROJECT):
        raise UserError("Real records must stay outside the project folder.")
    return folder


def in_use(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def serve(store: Store, token: str, port: int, open_browser: bool, game: GameLink | None = None) -> None:
    url = f"http://127.0.0.1:{port}/#token={token}"
    if open_browser:
        threading.Timer(1.0, webbrowser.open, [url]).start()
        print("The finance app is open in your browser. Close this window to stop it.", flush=True)
    else:
        print(url, flush=True)
    phone = Phone(store, port=port + 1)
    phone.open_if_paired()
    if game:
        game.push()
    uvicorn.run(create_app(store, token, port, WEB, phone=phone, game=game), host="127.0.0.1", port=port, access_log=False,
                log_level="warning", server_header=False)


def main() -> None:
    parser = argparse.ArgumentParser(prog="finance")
    parser.add_argument("--demo", action="store_true", help="made-up data in a temporary folder")
    parser.add_argument("--empty", action="store_true", help="with --demo, start with no data")
    parser.add_argument("--link-folder", type=Path, help="with --demo, where to put the copy for the game")
    parser.add_argument("--recover", action="store_true", help="set unreadable records aside and start empty")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--port", type=int, default=PORT)
    args = parser.parse_args()
    if not (WEB / "index.html").exists():
        raise UserError("The screens are not built yet. Run: npm run build")
    token = secrets.token_urlsafe(32)
    if args.demo:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            store = Store(Path(folder), MemoryKeyStore())
            if not args.empty:
                fill(store)
            inbox = args.link_folder or Path(folder) / "link"
            serve(store, token, args.port, not args.no_browser, GameLink(store, inbox, PracticeKeyStore(inbox)))
        return

    import keyring

    if in_use(args.port):  # already running: show it instead of starting a second copy
        running = keyring.get_password(WindowsKeyStore.service, SESSION)
        if not running:
            raise UserError(f"Another program is using port {args.port}.")
        webbrowser.open(f"http://127.0.0.1:{args.port}/#token={running}")
        return
    if args.recover:
        try:
            Store(real_folder(), WindowsKeyStore())
        except UserError:
            set_aside(real_folder())
        else:
            raise UserError("Your records open normally, so there is nothing to recover.")
    # Real records have no GameLink until chumo approves connecting them.
    store = Store(real_folder(), WindowsKeyStore())
    keyring.set_password(WindowsKeyStore.service, SESSION, token)
    try:
        serve(store, token, args.port, not args.no_browser)
    finally:
        keyring.delete_password(WindowsKeyStore.service, SESSION)


if __name__ == "__main__":
    try:
        main()
    except UserError as error:
        sys.exit(str(error))
