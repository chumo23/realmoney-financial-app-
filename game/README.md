# CapitalWorld game

One player in the virtual economy, on this PC only. Virtual money, with made-up pay and bills or copies of the records that the owner shares. It never imports or opens the finance app.

## Play
Open the CapitalWorld app and choose **Game**. The finance app starts this program and shows it in its window. The game is saved after every action in `%LOCALAPPDATA%\CapitalWorldGame`, together with one earlier game.

## For development sessions
| Task | Command |
|---|---|
| Start without a browser, with a throwaway save | `python -m game --no-browser --folder SOME_FOLDER` |
| Tests | `python -m pytest game/test_game.py` |

| File | Job |
|---|---|
| `world.py` | One game: actions, the month, the figures for the screens |
| `news.py` | Sentences about the month, by fixed rules |
| `save.py` | Saved games. Accepts only the engine's own classes, so an altered file cannot run code |
| `tries.py` | What-if and price tests on copies, in separate processes |
| `server.py` | Local service: this PC only, session key, port 5220 |
| `link.py` | Reads the finance app's inbox. `--link` takes what the owner shares, `--practice-link FOLDER` takes made-up records |
| `web/` | The screens. `app.css` is the finance app's style, `game.css` adds what is virtual |

It needs `research_prototype/` beside it and the approved packages NumPy, SciPy, FastAPI and Uvicorn.

## Rules worth knowing
- Every number comes from the engine. The screens repeat its order rule only to show a cost before you agree.
- Made-up pay and bills enter through `World._payday` and `World._real`, as `RealEvent`, at the start of each virtual month. A world made with shared records has no `_payday`. The choice is fixed when the world is made.
- `--stop-with PORT` ends the game when the program that started it ends. Never wait for standard input in a thread: on Windows that blocks SciPy from loading, and a new world hangs.
- An action happens in full or not at all. After any error the last saved game is loaded.
- Each action carries the number of the screen it was decided on. An old screen is refused.
- Copies for tests get new luck. With the game's own luck they would show the player's future.
- "Skip a year" stops early at serious events: a failed company you hold, a failed bank, a lost shop or home, a home sold.
