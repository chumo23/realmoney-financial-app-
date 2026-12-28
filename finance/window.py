"""One app out of two programs: the window, and the game that runs beside the records.

The game is a separate process with its own files and key. It gets nothing from here but a port and the address
of the page that may show it. The game holds a connection to this process. When this one ends, however it ends, that closes and the game stops.
"""

import asyncio
import os
import socket
import subprocess  # nosec B404
import sys
import threading
import time
import webbrowser
from collections.abc import AsyncIterator, Callable
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parent.parent
HIDDEN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Game:
    """The game's process. The screens ask for its address and show it in a frame."""

    def __init__(self, shown_by: str, *options: str):
        self.port = free_port()
        self.origin = f"http://127.0.0.1:{self.port}"
        self.command = [sys.executable, "-m", "game", "--no-browser", "--port", str(self.port), "--shown-by", shown_by,
                        *options]
        self.url: str | None = None
        self.process: subprocess.Popen[str] | None = None
        self.line: socket.socket | None = None
        self.lock = threading.Lock()

    @staticmethod
    def installed() -> bool:
        return (PROJECT / "game" / "__main__.py").exists()

    def start(self) -> None:
        with self.lock:
            if self.process and self.process.poll() is None:
                return
            self.url = None
            self._hang_up()
            self.line = socket.create_server(("127.0.0.1", 0))  # the game's connection waits here, never accepted
            stop_with = ["--stop-with", str(self.line.getsockname()[1])]
            self.process = subprocess.Popen(  # nosec B603
                [*self.command, *stop_with], cwd=PROJECT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL, text=True, creationflags=HIDDEN,
            )
            threading.Thread(target=self._wait_for_address, args=(self.process,), daemon=True).start()

    def _wait_for_address(self, process: "subprocess.Popen[str]") -> None:
        line = process.stdout.readline().strip() if process.stdout else ""
        if line.startswith(self.origin):
            self.url = line

    def status(self) -> dict[str, Any]:
        running = self.process is not None and self.process.poll() is None
        return {"running": running, "url": self.url if running else None}

    def _hang_up(self) -> None:
        if self.line:
            self.line.close()
            self.line = None

    def stop(self) -> None:
        with self.lock:
            self._hang_up()
            if self.process:
                try:
                    self.process.wait(10)
                except subprocess.TimeoutExpired:
                    self.process.kill()


class Windows:
    """Counts the open windows. Each page holds one request open for as long as it is there."""

    def __init__(self, clock: Callable[[], float] = time.monotonic):
        self.clock, self.open, self.since = clock, 0, clock()
        self.seen = False

    async def hold(self, gone: Callable[[], Any]) -> AsyncIterator[bytes]:
        self.open, self.seen = self.open + 1, True
        try:
            while not await gone():
                yield b"."
                await asyncio.sleep(1)
        finally:
            self.open -= 1
            self.since = self.clock()

    def all_closed(self) -> bool:
        """A reload closes a page for a moment, and a slow start can take a while to open the first one."""
        return not self.open and self.clock() - self.since > (8 if self.seen else 180)


def show(url: str, profile: Path) -> None:
    """Open the app in a window of its own. Edge comes with Windows. Without it, the usual browser opens a tab."""
    for base in ("PROGRAMFILES(X86)", "PROGRAMFILES"):
        edge = Path(os.environ.get(base, "")) / "Microsoft" / "Edge" / "Application" / "msedge.exe"
        if edge.is_absolute() and edge.exists():
            subprocess.Popen([  # nosec B603
                str(edge), f"--app={url}", f"--user-data-dir={profile}", "--no-first-run",
                "--no-default-browser-check", "--disable-sync", "--disable-extensions", "--disable-background-mode",
                "--window-size=1360,900",
            ])
            return
    webbrowser.open(url)


def tell(problem: str) -> None:
    """Say what went wrong, also when the app was started without a console."""
    if sys.stderr is not None and sys.stderr.isatty() or os.name != "nt":
        print(problem, file=sys.stderr)
        return
    import ctypes

    ctypes.windll.user32.MessageBoxW(None, problem, "CapitalWorld", 0x10)


