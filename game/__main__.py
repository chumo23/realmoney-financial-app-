"""Start the game: `python -m game`."""
import argparse
import os
import secrets
import socket
import sys
import threading
import webbrowser

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")       # the tests run on several processes instead

import uvicorn  # noqa: E402

from game import UserError, link  # noqa: E402
from game.save import default_folder  # noqa: E402
from game.server import create_app  # noqa: E402

PORT = 5220


def main():
    parser = argparse.ArgumentParser(prog="game")
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--folder", default=None, help="where the saved game is kept")
    parser.add_argument("--practice-link", metavar="FOLDER", help="take made-up records from the finance app's --demo --link-folder")
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    with socket.socket() as s:
        s.settimeout(0.5)
        if s.connect_ex(("127.0.0.1", args.port)) == 0:
            raise UserError(f"The game is already running, or another program uses port {args.port}. Close its window first.")
    token = secrets.token_urlsafe(32)
    inbox = link.practice(args.practice_link) if args.practice_link else None
    folder = args.folder or default_folder() / ("practice-link" if inbox else ".")
    app, url = create_app(folder, token, args.port, inbox), f"http://127.0.0.1:{args.port}/#token={token}"
    if args.no_browser:
        print(url, flush=True)
    else:
        threading.Timer(1.0, webbrowser.open, [url]).start()
        print("CapitalWorld is open in your browser. Close this window to stop it. Your game is saved after every action.", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=args.port, access_log=False, log_level="warning", server_header=False)


if __name__ == "__main__":
    try:
        main()
    except UserError as error:
        sys.exit(str(error))
