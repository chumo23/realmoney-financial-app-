"""Plain sentences about the month. Fixed rules on engine figures, strongest news first."""


def money(x):
    return f"V {abs(x):,.0f}"


def events(world, x, old):
    out = []
    for f, name in x["failed"]:
        held = old["held"].get(f, 0)
        out.append((9 if held else 5, "shares", f"{name} failed", f"You held {held:,} shares and lost all of it." if held else "It could not pay its debts. Its shareholders lost everything."))
    move = 100 * (x["market"] / old["market"] - 1)
    if abs(move) >= 4:
        out.append((7, "shares", f"Shares {'rose' if move > 0 else 'fell'} {abs(move):.0f}% this month", "All listed companies together, dividends included."))
    rate, then = 100 * x["series"]["policy_rate"], 100 * x["then"]["policy_rate"]
    if abs(rate - then) >= 0.2:
        out.append((4, "economy", f"Central bank rate {'up' if rate > then else 'down'} to {rate:.1f}%", f"It was {then:.1f}% three months ago. Bank loans follow this rate."))
    u, then = 100 * x["series"]["unemployment"], 100 * x["then"]["unemployment"]
    if abs(u - then) >= 1:
        out.append((6, "economy", f"{u:.1f}% of people are out of work", f"It was {then:.1f}% three months ago. " + ("Fewer people have wages to spend." if u > then else "More people have wages to spend.")))
    if x["failed_banks"]:
        out.append((8, "economy", f"{x['failed_banks']} {'bank has' if x['failed_banks'] == 1 else 'banks have'} failed", "Its losses can spread to banks that lent to it."))
    if x["stopped"] != old["stopped"]:
        n = x["stopped"]
        out.append((6, "economy", f"{n} {'bank has' if n == 1 else 'banks have'} stopped lending" if n else "All banks are lending again", "A bank stops when its own capital is too thin."))
    for f, s in x["shops"].items():
        p = s["profit"]
        out.append((3 if p >= 0 else 7, "shop", f"{x['names'][f]} {'earned' if p >= 0 else 'lost'} {money(p)}", "It is looking for one more worker." if s["short"] else f"It has {s['staff']} workers and sold {money(s['income'])}."))
        jump = 100 * (x["prices"][f] / old["prices"][f] - 1)
        if abs(jump) >= 10:
            out.append((7, "shop", f"Shares in {x['names'][f]} {'rose' if jump > 0 else 'fell'} {abs(jump):.0f}%", f"Investors changed their view of its profits. Your stake is worth {money(x['held'][f] * x['prices'][f])}."))
    for f in old["shops"]:
        if f not in x["shops"]:
            out.append((10, "shop", f"You no longer control {old['names'][f]}", ""))
    for how, _ in x.get("left", []):
        out.append((9, "homes", "Your home was sold", "The money, less the loan, is in your virtual cash.") if how == "sold" else
                   (10, "homes", "The bank took a home", "Twelve payments in a row were missed."))
    if x["homes"]:
        rent = old["rent"] - x["rent"]
        out.append((2, "homes", f"Your tenants paid {money(rent)}", "") if rent > 0 else (6, "homes", "You received no rent", "Loan payments still fall due."))
    return sorted(out, key=lambda x: -x[0])
