# CapitalWorld

A private money app for Windows, with a virtual economy to play in beside it.

- **My money** keeps your real accounts, income, spending, budgets, bills and savings goals.
- **Game** is a made-up economy with its own companies, homes, banks and prices. You join it with virtual money.
- **Phone app** (Android) keeps a second copy of your real records and syncs over your home Wi-Fi.

Your records stay on your own devices, encrypted. There is no cloud account, no bank login and no real trading. Nothing in the game can change your records or move real money.

![The Home screen, with made-up data](docs/guide/images/home.png)

*Every picture in this guide shows made-up data.*

## Contents

1. [Install](#1-install)
2. [Open and close the app](#2-open-and-close-the-app)
3. [Your first ten minutes](#3-your-first-ten-minutes)
4. [Everyday use](#4-everyday-use)
5. [Statements, budgets and plans](#5-statements-budgets-and-plans)
6. [Your phone](#6-your-phone)
7. [Back up and restore](#7-back-up-and-restore)
8. [The game](#8-the-game)
9. [Let real income and spending reach the game](#9-let-real-income-and-spending-reach-the-game)
10. [Privacy and security](#10-privacy-and-security)
11. [When something goes wrong](#11-when-something-goes-wrong)
12. [What the economy can and cannot teach](#12-what-the-economy-can-and-cannot-teach)
13. [For developers](#13-for-developers)

## 1. Install

Skip this part if CapitalWorld already opens on your PC.

You need 64-bit Windows, [Git](https://git-scm.com), [uv](https://docs.astral.sh/uv/) and [Node.js](https://nodejs.org). The project was built on Windows 11 with Node 24. uv takes care of Python 3.13.

Open PowerShell and run these one at a time. Replace `OWNER/REPOSITORY` with the address of this repository.

```powershell
git clone https://github.com/OWNER/REPOSITORY.git CapitalWorld
cd CapitalWorld
uv sync --frozen --no-build
npm ci --ignore-scripts
npm run build
```

Then double-click **Try with made-up data.cmd** in the folder. If the app opens with example accounts, everything works.

## 2. Open and close the app

| To do this | Do this |
|---|---|
| Open the app | Use the **CapitalWorld** icon if you have one, or double-click **Start finance app.cmd** |
| Practise safely | Double-click **Try with made-up data.cmd**. The practice copy is deleted when you close it |
| Close the app | Close the window. Everything is saved as you go |

The app opens in its own window through Microsoft Edge, or in your usual browser if Edge is missing.

The menu on the left has **Home, History, Statements, Budgets, Plans, Accounts, Settings** and **Game**. Screens marked **Real money** hold your own records. Screens marked **Virtual money** are the game.

## 3. Your first ten minutes

1. On **Home**, choose **Add account**.
2. Enter a name, a type, the balance at the start, and the starting date. The starting balance is not counted as income.
3. Repeat for each bank account, e-wallet, card or loan. For a card or loan, enter what you owe.
4. Type your first entry in the box at the top, such as `Lunch 12.50 cash`, and press **Add entry**.
5. Go to **Settings** and [save a backup](#7-back-up-and-restore).

**Account types:** Bank, E-wallet, Cash, Credit card, Loan, and Savings or investments. All amounts are in ringgit (MYR).

**Pick the starting date with care.** Entries can only be dated from that day onwards, and never in the future.

## 4. Everyday use

### Add an entry

Type it the way you would say it. The app fills in the form, and you check it before you press **Save**. A typed sentence never saves by itself.

![Adding an entry](docs/guide/images/add-entry.png)

| You type | The app reads |
|---|---|
| `Lunch 12.50 e-wallet` | An expense of RM12.50, Food, from your e-wallet |
| `Petrol 60 yesterday` | An expense of RM60, Transport, dated yesterday. You choose the account |
| `Salary 3800 bank` | Income of RM3,800 into your bank account |
| `top up e-wallet 50` | A transfer of RM50 into your e-wallet |

Words such as "bank" or "card" work while you have only one account of that type. Otherwise, type the account's name.

### Choose the right type

| What happened | Record it as |
|---|---|
| You bought something, also with a credit card | **Expense**, on the day you bought it |
| You were paid | **Income** |
| You paid your card bill | **Transfer** from your bank to the card. It is not spending again |
| You topped up an e-wallet, took out cash or put money into savings | **Transfer** |
| You paid a loan instalment | **Transfer** to the loan, with the interest under **Interest included**. Only the interest counts as spending |

### Fix, refund or repeat an entry

Open the entry from **Home**, **History** or its account. You can then:

- **Edit** or **Delete** it. Earlier versions are kept.
- **Record a refund**. It lowers the spending of the month you bought the item.
- **Make it repeat**, which turns it into a planned payment.

### When a balance is wrong

First look for a missing entry. If you can't find one, open the account, choose **Match real balance**, and enter what the real account shows today. The difference is recorded as an adjustment, not as income or spending.

### Find an old entry

**History** shows one month, one year or everything. Filter by category or account, or search your notes.

### Close an account or change categories

- To close an account, bring its balance to zero, open it, and choose **Close account**. Its history stays.
- Add, rename or hide categories in **Settings**.

## 5. Statements, budgets and plans

### Statements

Each month has a statement with income, spending, net, every account's start and end balance, and why the total changed. Use **Print or save as PDF** to keep a copy.

![A monthly statement](docs/guide/images/statement.png)

### Budgets

Choose **Set limit** beside a category. The limit applies from that month until you change it, and earlier months stay as they were. The small line on each bar marks today's point in the month, so you can see if you are spending ahead of it.

### Plans

![The Plans screen](docs/guide/images/plans.png)

- **Plan a payment** for rent, bills, subscriptions or your pay. It can happen once, or repeat every week, 2 weeks, month, 3 months, 6 months or year.
- When it happens, press **Record**. You can change the amount first. Press **Skip** if it doesn't happen this time.
- **Nothing is recorded until you press Record.** A plan alone never changes a balance.
- **Add a goal** to save towards something. Progress follows the balance of the account you choose. If goals share an account, the earliest date fills first.

## 6. Your phone

The phone app is called **Real money**. It holds its own copy, so it works away from home with the PC off. The game is not on the phone.

You need Android 8 or newer, a screen lock, and the app file (APK). The file is not in this repository. [Build it](#build-the-phone-app) on your PC, copy it to the phone, open it there, and allow the installation when Android asks.

**Pair the phone**

1. Connect the phone and PC to the same home Wi-Fi.
2. On the PC, open **Settings** and choose **Pair a phone**.
3. If Windows asks, allow the app on **private** networks.
4. Scan the code with the phone's camera. A code works for five minutes.
5. Check that both screens show the same number, then press **The numbers match** on the PC.

**Afterwards**

- They sync when both are on your home Wi-Fi and the app is open on both. You can also press **Sync now** on the phone.
- If you changed the same thing on both, the app shows **things to check** and asks which version is right.
- One phone can be paired at a time.
- **If you lose the phone,** remove it in Settings on the PC and erase it with Google's Find Hub. Removing it stops syncing but doesn't delete the phone's copy.

## 7. Back up and restore

**Do this early.** The key that opens your records is kept by Windows on this PC. If you reinstall Windows or the PC breaks, a backup is the way to get your records back.

**Save a backup**

1. Open **Settings** and find **Back up**.
2. Enter a passphrase of at least 12 characters, twice.
3. Press **Save backup**, and keep the file somewhere other than this PC.

Without the passphrase, nobody can open the backup, including you.

**Restore a backup**

In **Settings**, find **Restore**, choose the file and enter its passphrase. This replaces everything in the app. The backup is checked first, and nothing changes if the check fails. Afterwards, pair your phone again and turn game sharing on again if you use it.

**Don't put backups or records on GitHub**, even in a private repository.

## 8. The game

![The game's Overview](docs/guide/images/game-overview.png)

About 1,000 households, 100 companies, 950 homes and 8 banks each follow rules taken from economic research. Prices, jobs, profits and failures come out of what they do. It is an independent artificial economy, not a copy or forecast of Bursa Malaysia or any real market.

### Start

1. Choose **Game** in the menu.
2. Enter made-up pay, bills and savings, and press **Make a new world**. You can also [use your shared records](#9-let-real-income-and-spending-reach-the-game).
3. Wait about half a minute while the world gets 30 years of history.

`V` means virtual ringgit. V3,000 is about average pay in that world when you join.

### Each turn

1. Look around and decide. Doing nothing is allowed.
2. Press **Play one month**. Time only moves when you press it.
3. Read what changed and why, then decide again.

**Skip a year** plays up to 12 months, and stops early if something serious happens. The game saves after every action.

### The screens

| Screen | What you do there |
|---|---|
| **Overview** | See your virtual worth, and how your choices compare with an equal split of all shares and with the whole market |
| **Shares** | Buy and sell companies, split your cash equally over all of them, or buy control of one |
| **Homes** | Buy a home with or without a loan, let it to a tenant, or put it up for sale. You can own about 10 |
| **Shop** | Run a company you control: prices, pay, workers, machines and how much profit stays in it |
| **Economy** | Follow interest rates, jobs, prices and banks |
| **What if** | Change one cause, such as dearer loans, in copies of your world. Your own game does not change |

![The Shares screen](docs/guide/images/game-shares.png)

### Worth knowing

- **Trading costs money.** Each order has a 0.5% fee and moves the price a little. Control of a company costs 14% above the share price.
- **You can lose.** A failed company leaves its shareholders with nothing.
- **Loans have consequences.** Miss 12 home loan payments in a row and the bank takes the home. Payments you miss because of real bills are put off for free and don't count.
- **Your score ignores pay and bills,** so spending less in real life never improves it.
- **Idle virtual cash earns nothing.**
- **Your game** keeps the current world and one earlier one. If you start a third, the older of the two is deleted.

![The Economy screen](docs/guide/images/game-economy.png)

## 9. Let real income and spending reach the game

This is off until you turn it on.

1. In **My money**, open **Settings** and find **Virtual economy**.
2. Choose the date to share from. **You can't change this date later.**
3. Open **See what the game would get** to check exactly what is shared.
4. Press **Share with the game**.
5. Open **Game** and press **Play with my shared records**. If you already have a world, choose **Your game** first and start a new one.

| Shared | Never shared |
|---|---|
| Date, amount and kind (income, expense, refund, loan interest or fee) with a random ID | Names, notes, categories, accounts, balances, transfers between your accounts |

- RM1 counts as V1.
- **Each record counts once, when it arrives.** If you play several virtual months before your next real pay, those months bring no pay.
- A world uses either shared records or made-up pay. The choice is fixed when you make it.
- If a real bill is larger than your virtual cash, the rest waits with no interest or penalty, and nothing is sold. Paying a real bill is never a mistake here.
- **Stop sharing** ends new copies. The game keeps what it already has.

## 10. Privacy and security

| What | Where it is |
|---|---|
| Real records, encrypted | `%LOCALAPPDATA%\CapitalWorld\finance` |
| The key to your records | Windows Credential Manager |
| Copy shared with the game, encrypted with its own key | `%LOCALAPPDATA%\CapitalWorldLink` |
| Saved games | `%LOCALAPPDATA%\CapitalWorldGame` |

- Your records are outside the project folder, so they are not part of this repository.
- The app accepts connections from this PC only. The one exception is the phone connection, which is encrypted and opens only while you pair or have a paired phone.
- The game is a separate program. It never gets the key or the location of your records.
- Someone who can use your unlocked Windows account can open the app. Lock your PC when you leave it.

Details: [security policy](docs/toolkit/SECURITY_POLICY.md).

## 11. When something goes wrong

| What you see | What to do |
|---|---|
| "The screens are not built yet" | Run `npm run build` in the project folder |
| "Another program is using port 5210" | Close that program, or restart the PC, then open the app again |
| "The game has stopped" | Go back to **My money**, then open **Game** again |
| The phone can't find the PC | Check that both are on the same Wi-Fi and the app is open on the PC. Then enter the address shown under **Phone** in the PC's Settings into the phone's settings |
| "After the last sync, the two copies did not match" | Remove the phone in Settings, then pair it again |
| "These records were made by a newer version of the app" | You are running older code. Update the project. Don't delete the records |
| "Your records could not be opened", or the key is missing | See below |

**If your records will not open**, open PowerShell in the project folder and run:

```powershell
.venv\Scripts\python.exe -m finance --recover
```

This keeps the unreadable file under another name and starts the app empty, so that you can restore a backup. If your records open normally, it changes nothing and says so.

## 12. What the economy can and cannot teach

The rules come from published research, but most of their settings are hypothetical and the model has **not been validated against real markets**. Doing well in the game does not mean a strategy would work with real money. Nothing here is financial advice.

Known faults, among others:

- In tests, 86 of 100 worlds stayed stable over long periods. The target was 95. In the others, unemployment passed 20% at times.
- Homes earn too little compared with shares, although upkeep and tax are left out. Don't conclude that shares beat property.
- Home prices react too strongly to the number of homes for sale.
- A fall in what workers can make lowers unemployment slightly. In real economies it often does the opposite.
- Real shares have fewer extreme days than single shares here.

Read more: [limitations](docs/research/MODEL_LIMITATIONS.md), [test results](docs/research/VALIDATION_REPORT.md), [equations and sources](docs/research/MATHEMATICAL_SPECIFICATIONS.md), [rules of the economy](docs/simulation/ECONOMIC_RULEBOOK.md).

## 13. For developers

> **Never open real records during development.** Always start the finance app with `--demo`.

### How it fits together

```mermaid
flowchart LR
  P[Phone app] <-- encrypted sync, home Wi-Fi --> F
  F[Finance app] --> R[(Real records)]
  F -- one-way copy, off by default --> I[(Inbox)]
  I -- read only --> G[Game]
  G --> E[Economy engine]
  G --> S[(Saved games)]
```

| Folder | Contents |
|---|---|
| [`finance/`](finance/README.md) | Finance app: records, reports, encryption, phone sync |
| `finance_web/` | Its screens, in React and TypeScript |
| `phone/` | Android app, with the same screens |
| `real_inbox/` | Read-only access to the copy for the game |
| [`game/`](game/README.md) | The game and its screens |
| [`research_prototype/`](research_prototype/README.md) | Economy engine and its studies |
| `docs/` | Research, simulation design and toolkit records |
| `tests/`, `checks/` | Tests |

### Commands

| Task | Command |
|---|---|
| Start with made-up data | `uv run --frozen --no-build python -m finance --demo` |
| Build the screens | `npm run build` |
| Finance tests | `uv run --frozen --no-build pytest tests/finance` |
| Game tests | `uv run --frozen --no-build python -m pytest game/test_game.py` |
| Screen tests | `npm test` |
| Browser tests | `npx playwright install chromium` once, then `npx playwright test --project=finance` |

### Build the phone app

You also need a Java development kit and the Android SDK.

```powershell
cd phone
npm ci --ignore-scripts
npm run build
cd android
.\gradlew assembleRelease
```

The app is signed with the Android debug key of the PC that built it. Keep that key (`.android\debug.keystore` in your user folder). An update signed with another key only installs after you uninstall the app, which deletes the phone's copy.

### Before you change anything

- Read [CLAUDE.md](CLAUDE.md) for the project's rules, and the README of the part you are changing.
- Economic rules need a source and approval in the [model registry](docs/research/MODEL_REGISTRY.md).
- New packages follow the [security policy](docs/toolkit/SECURITY_POLICY.md).
- Never commit records, backups, keys or passphrases.
