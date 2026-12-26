# Finance app

Real accounts, income, expenses and budgets, kept in an encrypted file on this PC. Separate from the CapitalWorld simulation, which must never import this package.

## Use it
- **Try with made-up data.cmd** opens a practice copy that is deleted when it stops.
- **Start finance app.cmd** opens your own records. Close its window to stop the app.

Records live in `%LOCALAPPDATA%\CapitalWorld\finance`, outside this project. The key is in Windows Credential Manager. Use Settings to save a backup before anything else depends on the app.

If the records cannot be opened, run `.venv\Scripts\python.exe -m finance --recover`. It sets the unreadable file aside, starts empty, and lets you restore a backup.

## For development sessions
**Never open the real records or start the app without `--demo`.**

| Task | Command |
|---|---|
| Build the screens | `npm run build` |
| Tests | `uv run --frozen --no-build pytest tests/finance`, `npm test`, `npx playwright test --project=finance` |

| File | Job |
|---|---|
| `schema.py` | Tables. Entry, journal and posting history cannot be changed or deleted |
| `ledger.py` | Posting rules, corrections, checks |
| `reports.py` | Month totals, monthly statement, budgets, history, daily balances for the charts |
| `store.py` | Encryption, backup, restore, erase |
| `api.py` | Local service: this PC only, session token, no amounts in logs |
| `demo.py` | Made-up data |

The screens are in `finance_web/src`. `style.css` holds the dark glass design system: colour names, sizes and what each colour means. `charts.tsx` draws every chart without a chart package. `quick.ts` turns a typed sentence such as "Lunch 12.50 e-wallet" into form fields with fixed word rules, on this PC only. The font is Geist, kept in `font/` with its licence.

## Rules worth knowing
- Green is income, gains and the main action. Coral is spending, loss and warnings. Violet is savings and net worth.
- A typed sentence never saves by itself, and never changes a field the person set by hand.
- Money is whole sen. Accounts are negative when you owe.
- An edit adds a version and reverses the old postings. A refund counts in its purchase's month.
- The link to the game is not built. Each entry already keeps what it needs: ID, version, kind, date, amount and refund reference.
