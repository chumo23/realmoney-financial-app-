# Finance app

Real accounts, income, expenses and budgets, kept in an encrypted file on this PC. Separate from the CapitalWorld simulation, which must never import this package.

## Use it
- **Try with made-up data.cmd** opens a practice copy that is deleted when it stops.
- **Try both with made-up data.cmd** opens a practice copy together with the game. Turn on Settings, Virtual economy, to see the records arrive.
- **Start finance app.cmd** opens your own records. Close its window to stop the app.

Records live in `%LOCALAPPDATA%\CapitalWorld\finance`, outside this project. The key is in Windows Credential Manager. Use Settings to save a backup before anything else depends on the app.

If the records cannot be opened, run `.venv\Scripts\python.exe -m finance --recover`. It sets the unreadable file aside, starts empty, and lets you restore a backup.

## Your phone
Settings, Pair a phone, shows a code. Scan it with the phone's camera, check that both show the same number, and allow it. Each device then keeps its own copy, and they swap changes when both are on the home Wi-Fi with this app open. If both changed the same thing, the app keeps both versions and lists it under Please check. One phone can be paired at a time. Restoring a backup or erasing ends the pairing.

## For development sessions
**Never open the real records or start the app without `--demo`.**

| Task | Command |
|---|---|
| Build the screens | `npm run build` |
| Tests | `uv run --frozen --no-build pytest tests/finance`, `npm test`, `npx playwright test --project=finance` |
| Phone tests | `npm run phone:test-build`, then `npx playwright test --project=phone` |
| Phone app file | in `phone`: `npm ci --ignore-scripts`, `npm run build`, then in `phone/android`: `gradlew assembleRelease` |
| After any rule change | `python -m tests.finance.make_cases`, so that the phone's copy of the rules is tested against it |

| File | Job |
|---|---|
| `schema.py` | Tables. Entry, journal and posting history cannot be changed or deleted |
| `ledger.py` | Posting rules, corrections, checks |
| `reports.py` | Month totals, monthly statement, budgets, history, daily balances for the charts |
| `plans.py` | Planned payments and savings goals. They never change a balance |
| `store.py` | Encryption, backup, restore, erase, upgrades of older records |
| `changes.py` | The list of changes that devices swap: who made it, its number, and what that device had already seen |
| `records.py` | Accounts, categories and budget limits |
| `merge.py` | Takes in another device's changes, picks the version that counts, lists what to check |
| `phone.py` | Pairing and the one sealed door on the home network, port 5211. Closed when no phone is paired |
| `api.py` | Local service: this PC only, session token, no amounts in logs |
| `game_link.py` | The one-way copy for the game |
| `demo.py` | Made-up data |

The phone app is in `phone`. It shows the same screens and answers them itself from `finance_web/src/local`, a second copy of the rules held to the PC's answers by `cases.json`. `link.ts` is the other half of `phone.py`, `keep.ts` holds the records, and `native.ts` is everything Android does.

The screens are in `finance_web/src`. `style.css` holds the dark glass design system: colour names, sizes and what each colour means. `charts.tsx` draws every chart without a chart package. `quick.ts` turns a typed sentence such as "Lunch 12.50 e-wallet" into form fields with fixed word rules, on this PC only. The font is Geist, kept in `font/` with its licence.

## The link to the game
Settings, Virtual economy, turns on a one-way copy. It is off by default, and a restore turns it off again.

- The app writes to a separate encrypted file, the inbox, which has its own key. The game reads it with `real_inbox`, which opens it read-only and imports nothing from this package.
- A row holds a random ID, version, kind, date, amount in sen, and the expense a refund belongs to. Kinds: income, expense, refund, loan_interest, fee, deleted. A transfer sends only its fee or interest. Openings and adjustments are never sent.
- Only entries dated on or after the start date are sent, and refunds only when their expense was.
- What to send is worked out after every save by comparing the records with the inbox, so phone syncs and restores need nothing special. Versions in the inbox are its own and only rise.
- Apply rows in `seq` order, once each. In that order a refund is never larger than its expense.
- If the feed ID changes, the app has started a new inbox and nothing more will come for the old events.
- Practice: `python -m finance --demo --link-folder FOLDER` puts `inbox.db` and `practice-key.txt` in FOLDER, and `python -m game --practice-link FOLDER` plays on it. `finance_web/e2e/joined.spec.ts` tests the two programs together.

## Rules worth knowing
- Green is income, gains and the main action. Coral is spending, loss and warnings. Violet is savings and net worth.
- A typed sentence never saves by itself, and never changes a field the person set by hand.
- Money is whole sen. Accounts are negative when you owe.
- An edit adds a version and reverses the old postings. A refund counts in its purchase's month.
- The link to the game (`game_link.py`) works with made-up data only. Real records get no link until chumo approves it: `__main__.py` gives a `GameLink` to `--demo` alone, and a test holds it there.
- A planned payment becomes an entry only when the person records it. The entry's ID is worked out from the plan and the due date, so the same payment cannot be recorded twice.
- Next due dates and goal progress are worked out each time, never stored. Goals that share an account fill from its balance, the earliest date first.
- To change the tables, raise `SCHEMA_VERSION`, add the new part to `UPGRADES`, and keep older backups restorable. The file from before an upgrade is kept as `ledger-before-upgrade.db`.
- Every write goes through `changes.write`. The other tables, balances included, are worked out from that list on each device and never sent.
- A change that a device made after seeing another replaces it. Two that crossed are both kept: a kept version counts over a deleted one, then the later one counts, and the person is asked.
- A restored, erased or replaced copy gets a new device ID, so that no change number is ever used twice.
