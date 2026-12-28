"""One app out of two programs: they start together, and stop when the last window closes."""

import http.client
import json
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

from finance.window import Game, Windows

ROOT = Path(__file__).resolve().parents[2]


def answers(port):
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def until(check, seconds=30):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if check():
            return True
        time.sleep(0.1)
    return False


def test_a_reload_does_not_stop_the_app():
    now = [0.0]
    windows = Windows(lambda: now[0])
    now[0] = 100
    assert not windows.all_closed()  # the first window may open slowly
    now[0] = 181
    assert windows.all_closed()
    windows.seen, windows.since = True, 200
    now[0] = 205
    assert not windows.all_closed()
    now[0] = 209
    assert windows.all_closed()
    windows.open = 1
    assert not windows.all_closed()


@pytest.fixture
def game(tmp_path):
    if not Game.installed():
        pytest.skip("the game is not beside the finance app")
    game = Game("http://127.0.0.1:5210", "--folder", str(tmp_path / "game"))
    yield game
    game.stop()


def test_the_game_starts_can_be_framed_by_one_page_and_stops(game):
    assert game.status() == {"running": False, "url": None}
    game.start()
    assert until(lambda: game.status()["url"]) and until(lambda: answers(game.port))
    con = http.client.HTTPConnection("127.0.0.1", game.port)
    con.request("GET", "/")
    policy = con.getresponse().getheader("Content-Security-Policy")
    assert policy and "frame-ancestors http://127.0.0.1:5210;" in policy
    con.close()
    process = game.process
    game.start()  # already running: nothing new
    assert game.process is process
    game.stop()
    assert process.poll() == 0 and not answers(game.port)
    game.start()
    assert until(lambda: game.status()["url"])


def test_a_world_and_a_what_if_test_finish_in_the_apps_own_game(game):
    """On Windows, the way the game waited for the app's end once stopped both."""
    game.start()
    assert until(lambda: game.status()["url"]) and until(lambda: answers(game.port))
    headers = {"X-Session-Token": game.url.split("token=")[1], "Content-Type": "application/json"}

    def ask(path, body=None):
        con = http.client.HTTPConnection("127.0.0.1", game.port, timeout=60)
        con.request("GET" if body is None else "POST", f"/api/{path}", body and json.dumps(body), headers)
        answer = con.getresponse()
        assert answer.status == 200
        found = json.loads(answer.read())
        con.close()
        return found

    ask("new", {"seed": 5})
    assert until(lambda: ask("progress")["making"] is None, 120)
    state = ask("game")
    assert state["game"] and not state["failure"]
    ask("test", {"revision": state["game"]["revision"], "kind": "cause", "cause": "supply loss"})
    assert until(lambda: ask("progress")["testing"] is None, 180)
    assert not ask("progress")["failure"]
    ask("test", {"revision": state["game"]["revision"], "kind": "cause", "cause": "bank loss"})
    game.stop()  # in the middle of a test
    assert not answers(game.port)


def test_the_game_ends_when_the_app_is_killed(tmp_path):
    if not Game.installed():
        pytest.skip("the game is not beside the finance app")
    code = ("import sys, time; from finance.window import Game; "
            f"g = Game('http://127.0.0.1:5210', '--folder', {str(tmp_path / 'g')!r}); g.start(); "
            "print(g.port, flush=True); time.sleep(60)")
    app = subprocess.Popen([sys.executable, "-c", code], cwd=ROOT, stdout=subprocess.PIPE, text=True)
    assert app.stdout
    port = int(app.stdout.readline())
    assert until(lambda: answers(port))
    app.kill()
    app.wait()
    app.stdout.close()
    assert until(lambda: not answers(port), 10)


def test_the_app_stops_after_the_last_page_closes(tmp_path):
    """The whole program with made-up data, with a plain connection in place of the window."""
    code = ("import sys, finance.__main__ as m; m.show = lambda url, profile: print(url, flush=True); "
            "sys.argv = ['finance', '--demo', '--empty', '--port', '5250']; m.main()")
    app = subprocess.Popen([sys.executable, "-c", code], cwd=ROOT, stdout=subprocess.PIPE, text=True)
    try:
        assert app.stdout
        url = ""
        while "token=" not in url:
            url = app.stdout.readline()
        con = http.client.HTTPConnection("127.0.0.1", 5250)
        con.request("GET", "/api/open", headers={"X-Session-Token": url.strip().split("token=")[1]})
        assert con.getresponse().status == 200
        time.sleep(10)
        assert app.poll() is None  # one page is still open
        con.close()
        assert app.wait(30) == 0
    finally:
        app.kill()
        if app.stdout:
            app.stdout.close()
