# Economic rulebook

**v1.0, 24 December 2026. Section 0 was approved with the architecture.** Rules are `ACCOUNTING` unless marked.

> CapitalWorld's simulation is an independent artificial economy governed by research-backed real-world economic principles, not a replica or forecasting system of the actual stock market.

## 0. Rules of the virtual economy
1. **Nothing important is scripted.** Prices, wages, profits, failures and cycles come from decisions by households, firms, banks and investors.
2. **No one can spend money they do not have**, unless someone lends it.
3. **Every price needs a buyer and a seller**, or a dealer who takes the other side and bears the risk.
4. **Firms can fail**, including yours. Owners lose their stake first, then lenders.
5. **No agent knows the future.** They use past information and limited search.
6. **You follow the same rules as everyone else.** There is no bonus or penalty for being the player.
7. **Scenarios change causes, not results.** A scenario may cut productivity or tighten lending. It may not set a share price or an inflation rate.
8. **Every parameter is labelled** with its source, or as uncalibrated with a reason and a tested range.

## 1. Real life to virtual world, one way only

| Real event | Virtual effect |
|---|---|
| Income received | Virtual cash increases |
| Expense paid | Virtual cash decreases |
| Transfer between own accounts | None |
| Refund | Reverses the original expense, up to its amount |
| Correction or deletion | Reversal entry plus a new entry. Nothing is overwritten |
| Loan received | None. It is not income |
| Loan principal repaid | None. It is not an expense |
| Loan interest or fees | Virtual cash decreases |
| Buying a real asset, such as a house or shares | None. Cash became an asset. Fees and taxes count as expenses |
| Selling a real asset | None for the sale price. No virtual gain is created |
| Card purchase | Expense on the purchase date. Paying the card bill is a transfer |
| Foreign currency | Converted once at the recorded rate for that date |

These are proposals. The asset and loan rows matter most, because treating them as spending or income would distort virtual capital.

Each real event carries a unique ID and version, so receiving it twice has no effect. Pending transactions are not copied until they settle.

**Nothing in the virtual world can create, change or delete a real record or move real money.**

## 2. When virtual cash is too low
1. Use virtual cash.
2. Record the rest as a **sync balance owed**, with no interest, penalty or forced sale (`GAMEPLAY`).
3. Later real income clears it first.
4. New virtual purchases wait until it is cleared.

5. A home loan payment that you cannot make because of real bills is put off without interest and joins the money owed (`GAMEPLAY`). Without this, a large bill could cost you a virtual home.

This can never read as "you should not have paid that bill".

## 3. Necessary spending is never discouraged
- The investment score uses time-weighted returns on what you hold (PLY-03), which real deposits and spending do not change. Cash is left out.
- No streak, badge, ranking or message may reward spending less on food, housing, health, transport to work, education, insurance, debt payments or family support.
- Virtual net worth is not used for ranking, because it mostly reflects real income.

## 4. Market rules
- No share has a hidden advantage.
- No signal predicts the market.
- Every trade pays dated, itemised costs.
- Interest, dividends and fees are posted when due.
- Borrowing to buy shares and short selling are off until their rules are researched. Home loans follow the landlords' rule of stage 4.
- A company that replaces a failed one can be bought after a year of its own accounts.
- Control of a company costs a premium over the share price. The owner decides price, pay, staff, machines and payout, and can lose the stake but nothing more.
- One player can own at most 1% of all homes, about 10 here (`GAMEPLAY`).
- Money paid to you returns to circulation over a year, so a rich player does not drain the economy (`ADAPTED`). Your own cash is not affected.

## 5. Scenario rules
- No scenario needs real market data.
- A scenario sets starting conditions and shocks from published research or a documented hypothetical value.
- "Technological breakthrough" is `UNVALIDATED` until research supports its size and timing.
- Players see that a scenario is hypothetical before it starts and in its results.

## 6. Words the game may use
"In this simulation", "range of outcomes", "estimate". Not "will", "guaranteed", "expected profit" or "proven strategy".
