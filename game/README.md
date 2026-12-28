# CapitalWorld game

One player in the virtual economy, on this PC only. Virtual money and made-up pay and bills. It never imports or opens the finance app.

## Play
Open **Play CapitalWorld.cmd** in this folder. Close its window to stop. The game is saved after every action in `%LOCALAPPDATA%\CapitalWorldGame`, together with one earlier game.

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
| `link.py` | Reads the finance app's inbox. `--practice-link FOLDER` takes its made-up records. Real records are not connected |
| `web/` | The screens. `app.css` is the finance app's style, `game.css` adds what is virtual |

It needs `research_prototype/` beside it and the approved packages NumPy, SciPy, FastAPI and Uvicorn.

## Rules worth knowing
- Every number comes from the engine. The screens repeat its order rule only to show a cost before you agree.
- Made-up pay and bills enter through `World._payday` and `World._real`, as `RealEvent`, at the start of each virtual month. A real link would replace `_payday`.
- An action happens in full or not at all. After any error the last saved game is loaded.
- Each action carries the number of the screen it was decided on. An old screen is refused.
- Copies for tests get new luck. With the game's own luck they would show the player's future.
- "Skip a year" stops early at serious events: a failed company you hold, a failed bank, a lost shop or home, a home sold.
