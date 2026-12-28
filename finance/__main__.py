"""Start the app: `python -m finance`. Use `--demo` for made-up data that disappears afterwards."""

import argparse
import os
import secrets
import socket
import sys
import tempfile
import threading
import time
from pathlib import Path

import uvicorn

from finance.api import create_app
from finance.demo import fill
from finance.errors import UserError
from finance.game_link import GameLink, LinkKeyStore, PracticeKeyStore
from finance.phone import Phone
from finance.store import MemoryKeyStore, Store, WindowsKeyStore, set_aside
from finance.window import Game, Windows, show, tell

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


def link_folder() -> Path:
    """The inbox lies apart from the records, so the game never needs a path into their folder."""
    return real_folder().parent.parent / "CapitalWorldLink"


def window_folder() -> Path:
    return real_folder().parent.parent / "CapitalWorldWindow"


def in_use(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def serve(store: Store, token: str, port: int, open_browser: bool, game: GameLink, profile: Path,
          *options: str) -> None:
    """Run until the last window closes, or, without a window, until the process is stopped."""
    url = f"http://127.0.0.1:{port}/#token={token}"
    played = Game(f"http://127.0.0.1:{port}", *options) if Game.installed() else None
    windows = Windows()
    phone = Phone(store, port=port + 1)
    phone.open_if_paired()
    game.push()
    app = create_app(store, token, port, WEB, phone=phone, game=game, played=played, windows=windows)
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, access_log=False, log_level="warning",
                                           server_header=False, timeout_graceful_shutdown=2))

    def watch() -> None:
        while not server.started:
            time.sleep(0.05)
        if open_browser:
            show(url, profile)
        while open_browser and not windows.all_closed():
            time.sleep(1)
        server.should_exit = open_browser

    if not open_browser:
        print(url, flush=True)
    threading.Thread(target=watch, daemon=True).start()
    if played:
        played.start()
    try:
        server.run()
    finally:
        if played:
            played.stop()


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
            serve(store, token, args.port, not args.no_browser, GameLink(store, inbox, PracticeKeyStore(inbox)),
                  Path(folder) / "window", "--practice-link", str(inbox), "--folder", str(Path(folder) / "game"))
        return

    import keyring

    if in_use(args.port):  # already running: show it instead of starting a second copy
        running = keyring.get_password(WindowsKeyStore.service, SESSION)
        if not running:
            raise UserError(f"Another program is using port {args.port}.")
        show(f"http://127.0.0.1:{args.port}/#token={running}", window_folder())
        return
    if args.recover:
        try:
            Store(real_folder(), WindowsKeyStore())
        except UserError:
            set_aside(real_folder())
        else:
            raise UserError("Your records open normally, so there is nothing to recover.")
    store = Store(real_folder(), WindowsKeyStore())
    keyring.set_password(WindowsKeyStore.service, SESSION, token)
    try:
        # The link is off until the person turns it on in Settings.
        serve(store, token, args.port, not args.no_browser, GameLink(store, link_folder(), LinkKeyStore()),
              window_folder(), "--link")
    finally:
        keyring.delete_password(WindowsKeyStore.service, SESSION)


if __name__ == "__main__":
    if sys.stdout is None:  # started without a console
        sys.stdout = open(os.devnull, "w")  # noqa: SIM115
    try:
        main()
    except UserError as error:
        tell(str(error))
        sys.exit(1)
    except Exception as error:  # noqa: BLE001
        # The type only: an error's text could hold an amount or a note.
        tell(f"The app stopped because of an error ({type(error).__name__}). Your saved records are not affected.")
        sys.exit(1)
