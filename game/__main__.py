"""Start the game: `python -m game`."""
import argparse
import multiprocessing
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


def stop_with(port, table):
    """The finance app holds a connection open. When it closes, for whatever reason, the game ends too.

    Not standard input: on Windows, a thread that waits for input blocks SciPy from loading."""
    try:
        with socket.create_connection(("127.0.0.1", port)) as s:
            s.recv(1)
    except OSError:
        pass
    table.stopped = True                                 # a running test ends after the copy in progress
    with table.lock:                                     # never in the middle of a save
        for worker in multiprocessing.active_children():
            worker.terminate()
        os._exit(0)


def main():
    parser = argparse.ArgumentParser(prog="game")
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--folder", default=None, help="where the saved game is kept")
    parser.add_argument("--practice-link", metavar="FOLDER", help="take made-up records from the finance app's --demo --link-folder")
    parser.add_argument("--link", action="store_true", help="take the records that the finance app shares, if the owner has turned sharing on")
    parser.add_argument("--shown-by", metavar="ORIGIN", help="the one page that may show the game in a frame")
    parser.add_argument("--stop-with", type=int, metavar="PORT", help="stop when the program listening on this port ends")
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    with socket.socket() as s:
        s.settimeout(0.5)
        if s.connect_ex(("127.0.0.1", args.port)) == 0:
            raise UserError(f"The game is already running, or another program uses port {args.port}. Close its window first.")
    token = secrets.token_urlsafe(32)
    inbox = link.practice(args.practice_link) if args.practice_link else link.shared if args.link else None
    folder = args.folder or default_folder() / ("practice-link" if args.practice_link else ".")
    app, url = create_app(folder, token, args.port, inbox, args.shown_by), f"http://127.0.0.1:{args.port}/#token={token}"
    if args.no_browser:
        print(url, flush=True)
    else:
        threading.Timer(1.0, webbrowser.open, [url]).start()
        print("CapitalWorld is open in your browser. Close this window to stop it. Your game is saved after every action.", flush=True)
    if args.stop_with:
        threading.Thread(target=stop_with, args=(args.stop_with, app.state.table), daemon=True).start()
    uvicorn.run(app, host="127.0.0.1", port=args.port, access_log=False, log_level="warning", server_header=False)


if __name__ == "__main__":
    try:
        main()
    except UserError as error:
        sys.exit(str(error))
