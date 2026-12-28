"use strict";
/* The game's screens. Every figure comes from the local service; this file only draws it and sends decisions. */
{
	const $ = (q, from = document) => from.querySelector(q);
	const ICONS = {
		home: "M4 11l8-7 8 7v8a1 1 0 0 1-1 1h-4v-6H9v6H5a1 1 0 0 1-1-1z", overview: "M4 4h7v9H4zM13 4h7v5h-7zM13 11h7v9h-7zM4 15h7v5H4z",
		shares: "M4 20V9M10 20V4M16 20v-8M21 20H3", shop: "M5 10v10h14V10M3 10l2-6h14l2 6zM10 20v-5h4v5", economy: "M3 12h4l3-8 4 16 3-8h4",
		money: "M4 7h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2zM4 7l11-3v3M16 13.5h.01",
		whatif: "M12 20V12M12 12L6 5M12 12l6-7M6 9V5h4M18 9V5h-4",
	};
	const icon = (n) => `<svg aria-hidden="true" class="icon" width="20" height="20" viewBox="0 0 24 24"><path d="${ICONS[n]}"/></svg>`;
	/* Inside the finance app this page is a frame. The two exchange three words: "shown" comes in, "money" and "settings" go out. */
	const framed = parent !== window;
	const VIEWS = { overview: "Overview", shares: "Shares", homes: "Homes", shop: "Shop", economy: "Economy", whatif: "What if" };
	const comma = (x, n = 0) => Math.abs(x).toLocaleString("en-MY", { minimumFractionDigits: n, maximumFractionDigits: n });
	const V = (x, n = 0) => `${Math.round(x * 100) < 0 ? "− " : ""}V ${comma(x, n)}`;
	const P = (x) => `V ${comma(x, x < 1 ? 3 : 2)}`;
	const change = (x, n = 0) => `<span class="money ${x < 0 ? "minus" : "plus"}">${x < 0 ? "−" : "+"} V ${comma(x, n)}</span>`;
	const pct = (x, n = 1) => `${x < -0.5 * 10 ** -n ? "−" : ""}${comma(x, n)}%`;
	const signed = (x, n = 1) => `${Math.abs(x) < 0.5 * 10 ** -n ? "" : x < 0 ? "−" : "+"}${comma(x, n)}%`;
	const when = (m) => `Year ${Math.floor(m / 12) + 1}, month ${(m % 12) + 1}`;
	const clamp = (x, a, b) => Math.min(Math.max(x, a), b);
	const yearly = (x, months) => 100 * (x ** (12 / Math.max(months, 1)) - 1);
	const plural = (n, one, many = `${one}s`) => `${comma(n)} ${n === 1 ? one : many}`;

	/* The key arrives in the address once and is then kept for this tab only. */
	const given = new URLSearchParams(location.hash.slice(1)).get("token");
	if (given) { sessionStorage.setItem("key", given); history.replaceState(null, "", "#overview"); }
	const KEY = sessionStorage.getItem("key") || "";

	let G = null, D = null, busy = false;
	const S = { view: "overview", company: null, side: "buy", part: 25, sort: "value", find: "", home: null, loan: 100, cause: "supply loss", shows: "shares", shop: null, choice: null };
	const now = () => D.now;
	const price = (f, back = 0) => D.prices[D.prices.length - 1 - back][f];
	const series = (c, back = 0) => D.series[c].at(-1 - back);
	const span = (c, n) => D.series[c].slice(-n - 1);
	const held = (f) => now().held[f] || 0;
	const mine = (f) => now().shops.find((s) => s.id === f);
	const older = (f) => D.age[f];

	async function ask(path, body) {
		const r = await fetch(`/api/${path}`, { method: body ? "POST" : "GET", headers: { "x-session-token": KEY, ...(body ? { "content-type": "application/json" } : {}) }, body: body && JSON.stringify(body) })
			.catch(() => { throw new Error(`The game has stopped. ${framed ? "Go back to My money, then open the game again." : "Start it again from its shortcut."}`); });
		const data = await r.json().catch(() => null);
		if (!r.ok) throw new Error(data?.error || "Something went wrong.");
		return data;
	}
	function take(state) { G = state; D = state.game; }
	/* Sends one decision. The answer holds the whole new state. */
	async function decide(path, body = {}) {
		if (busy) return null;
		busy = true;
		document.body.classList.add("busy");
		try {
			const state = await ask(path, { revision: D?.revision ?? 0, ...body });
			take(state);
			draw();
			if (state.text) say(state.text);
			return state;
		} catch (error) {
			say(error.message);
			await ask("game").then((s) => { take(s); draw(); }).catch(() => {});
			return null;
		} finally {
			busy = false;
			document.body.classList.remove("busy");
		}
	}

	/* Charts. Every series holds one value a month. */
	function chart(lines, { height = 200, ends = [], label = "", band = null, unit = (x) => comma(x), zero = false } = {}) {
		const every = [...lines.flatMap((l) => l.data), ...(band ? [...band[0], ...band[1]] : []), ...(zero ? [0] : [])];
		let lo = Math.min(...every), hi = Math.max(...every);
		const pad = (hi - lo || Math.abs(hi) || 1) * 0.08;
		lo -= pad; hi += pad;
		const y = (v) => ((hi - v) / (hi - lo)) * height;
		const path = (d) => d.map((v, i) => `${i ? "L" : "M"}${((i / (d.length - 1)) * 1000).toFixed(1)} ${y(v).toFixed(1)}`).join("");
		const raw = (hi - lo) / 4, ten = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 2.5, 5, 10].map((k) => k * ten).find((k) => k >= raw);
		const ticks = [];
		for (let v = Math.ceil(lo / step) * step; v < hi; v += step) ticks.push(Math.abs(v) < step / 1e6 ? 0 : v);
		return `<figure class="chart" role="img" aria-label="${label}"><svg aria-hidden="true" height="${height}" viewBox="0 0 1000 ${height}" preserveAspectRatio="none">
${ticks.map((v) => `<path class="grid" d="M0 ${y(v).toFixed(1)}H1000"/>`).join("")}
${band ? `<path class="band" d="${path(band[1])}${band[0].map((v, i) => [i, v]).reverse().map(([i, v]) => `L${((i / (band[0].length - 1)) * 1000).toFixed(1)} ${y(v).toFixed(1)}`).join("")}Z"/>` : ""}
${lines.map((l) => `<path class="${l.as}" d="${path(l.data)}"/>`).join("")}</svg>
${ticks.map((v) => `<span class="tick" style="top:${y(v).toFixed(0)}px">${unit(v)}</span>`).join("")}
${ends.length ? `<div class="ends">${ends.map((e) => `<span>${e}</span>`).join("")}</div>` : ""}</figure>`;
	}
	const keys = (list) => `<ul class="keys">${list.map(([c, t]) => `<li style="--c:${c}">${t}</li>`).join("")}</ul>`;
	const newsItem = ([view, title, text]) => `<li>${icon(view === "homes" ? "home" : view)}<span><a href="#${view}">${title}</a><small>${text}</small></span></li>`;

	/* --- Overview --- */
	function overview() {
		const x = now(), n = D.played, was = D.worth.at(-2) ?? x.worth, stake = x.shops.reduce((a, s) => a + held(s.id) * price(s.id), 0);
		const you = D.score.at(-1), even = D.even.at(-1), market = D.market.at(-1);
		const parts = [["Cash", x.cash, "#cfd5da"], ["Shares", x.shares - stake, "var(--violet)"], [x.shops.length > 1 ? "Your shops" : "Your shop", stake, "var(--pink)"], ["Homes, before loans", x.homes, "var(--teal)"]].filter((p) => p[1] > 0.5);
		const total = parts.reduce((a, p) => a + p[1], 0) || 1;
		const lines = [["market", "all"], ["even", "even"], ["score", "you"]].map(([k, as]) => ({ as, data: D[k].map((v) => 100 * v) }));
		const title = n < 12 ? `Your choices ${you < 1 ? "lost" : "grew"} ${pct(Math.abs(100 * (you - 1)))} so far` : `Your choices ${you < 1 ? "lost" : "grew"} ${pct(Math.abs(yearly(you, n)))} a year`;
		const rate = (v) => (n < 12 ? signed(100 * (v - 1)) : `${signed(yearly(v, n))} a year`);
		const rent = x.own.reduce((a, h) => a + h.rent, 0), due = x.own.reduce((a, h) => a + monthly(h.loan, x.mortgage_rate, h.months_left), 0);
		return `<div class="split"><div>
<section><p class="label">Virtual worth</p><p class="biggest money">${V(x.worth)}</p>${n ? `<p>${change(x.worth - was)} since last month</p>` : `<p>${x.worth > 0 ? "Your first money has arrived. Decide what to do with it, then play the month." : "No money has arrived yet. You can play months while you wait."}</p>`}</section>
${n ? `<section><h2>${title}</h2>
${keys([["var(--violet-light)", `You ${rate(you)}`], ["var(--orange)", `Equal split of all shares ${rate(even)}`], ["#cfd5da", `Whole market ${rate(market)}`]])}
${chart(lines, { height: 230, ends: ["Start, 100", "Now"], label: `Growth of 100 since the start: you ${comma(100 * you)}, equal split ${comma(100 * even)}, whole market ${comma(100 * market)}` })}
<p class="quiet-text">Pay and bills are left out, so real spending never changes this score. Loan costs are not in it either. This is one world, and luck plays a large part.</p></section>
<section><h2>What happened last</h2><ul class="news">${D.last?.events.map(newsItem).join("") || "<li><span>A quiet month</span></li>"}</ul></section>` : `<section><h2>How it works</h2><ol class="steps"><li>${G.linked ? "Copies of your real income and bills change your virtual cash when they arrive." : "Your made-up pay and bills change your virtual cash each month."}</li><li>Buy shares, homes or a whole shop when you can afford them. Doing nothing is allowed.</li><li>Press Play one month. Households, shops and banks then act by their own rules, and you see what changed.</li></ol></section>`}</div>
<div><section class="glass"><h2>What you own</h2><div class="own" aria-hidden="true">${parts.map((p) => `<i style="flex:${p[1] / total};background:${p[2]}"></i>`).join("")}</div>
<ul>${parts.map((p) => `<li><span class="swatch" style="background:${p[2]}"></span>${p[0]}<span class="money">${V(p[1])}</span></li>`).join("") || "<li>Nothing yet</li>"}
${x.home_loans ? `<li><span class="swatch"></span>Home loans<span class="money minus">${V(x.home_loans)}</span></li>` : ""}${x.sync_owed ? `<li><span class="swatch"></span>Real bills still waiting<span class="money minus">${V(x.sync_owed)}</span></li>` : ""}</ul></section>
<section><h2>Your decisions</h2><ul class="next">
<li><span>${V(x.cash)} is not invested<small style="display:block">Idle cash earns nothing here</small></span><a href="#shares">Buy shares</a></li>
${x.shops.map((s) => `<li><span>${D.names[s.id]} ${s.profit < 0 ? "lost" : "earned"} ${V(Math.abs(s.profit))}<small style="display:block">${plural(s.staff, "worker")}, prices ${pct(100 * (s.price / s.cost - 1), 0)} ${s.price < s.cost ? "below" : "above"} cost</small></span><a href="#shop" data-shop="${s.id}">Run the shop</a></li>`).join("")}
${x.own.length ? `<li><span>Rent ${V(rent)}, loan payments ${V(due)}<small style="display:block">You ${rent < due ? "add" : "keep"} ${V(Math.abs(rent - due))} a month</small></span><a href="#homes">See your ${x.own.length === 1 ? "home" : "homes"}</a></li>` : ""}</ul></section>
${D.log.length ? `<section><h2>What you did before</h2><ul class="news">${[...D.log].reverse().slice(0, 5).map(done).join("")}</ul></section>` : ""}</div></div>`;
	}
	function done([m, what, name, a, b]) {
		const text = { buy: `Bought ${comma(a)} shares of ${name} for ${V(b, 2)}`, sell: `Sold ${comma(a)} shares of ${name} for ${V(b, 2)}`, split: `Split ${V(b)} over ${a} companies`, control: `Bought control of ${name} for ${V(b)}`, home: `Bought a home for ${V(b)}, with ${a ? `a loan of ${V(a)}` : "no loan"}` }[what];
		return `<li><span>${text}<small>${when(m)}</small></span></li>`;
	}

	/* --- Shares --- */
	function companies() {
		const x = now(), rows = D.names.map((name, f) => ({
			f, name, price: price(f), year: older(f) >= 12 ? 100 * (price(f) / price(f, Math.min(12, D.prices.length - 1)) - 1) : null, earn: (100 * x.profit[f]) / price(f), debt: x.debt[f], value: held(f) * price(f), n: held(f),
		})).filter((r) => (!x.off.includes(r.f) || r.n) && r.name.toLowerCase().includes(S.find.toLowerCase()));
		const by = { value: (a, b) => b.value - a.value || b.price - a.price, year: (a, b) => (b.year ?? -1e9) - (a.year ?? -1e9), earn: (a, b) => b.earn - a.earn, debt: (a, b) => b.debt - a.debt, control: (a, b) => a.price - b.price, name: (a, b) => a.name.localeCompare(b.name) };
		return rows.sort(by[S.sort]);
	}
	const rowsHtml = () => companies().map((r) => `<tr class="${r.f === S.company ? "on" : ""}"><th scope="row"><button data-company="${r.f}" aria-pressed="${r.f === S.company}">${r.name}<small>${mine(r.f) ? "Your shop" : r.n ? `You hold ${comma(r.n)}` : "&nbsp;"}</small></button></th><td>${P(r.price)}</td><td class="${r.year < 0 ? "minus" : "plus"}">${r.year === null ? "New" : signed(r.year, 0)}</td><td class="extra">${pct(r.earn, 0)}</td><td class="extra">${comma(r.debt, 1)}×</td></tr>`).join("") || `<tr><td colspan="5" class="none">No listed company has that name.</td></tr>`;
	/* The engine's own order rule: value, fee and the move the order causes. The engine works it out again when you order. */
	function quote(f, n) {
		const move = D.impact * n, value = Math.abs(n) * price(f) * Math.exp(move / 2);
		return { value, fee: D.fee * value, move: 100 * (Math.exp(move) - 1) };
	}
	function order() {
		const f = S.company, x = now(), buy = S.side === "buy";
		let most = buy ? Math.min(x.dealer[f], x.cash / (price(f) * (1 + D.fee))) : held(f);
		if (buy) for (let i = 0; i < 60; i++) { const q = quote(f, Math.floor(most)); if (q.value + q.fee <= x.cash - 0.02) break; most *= 0.985; }
		const n = Math.max(Math.floor((Math.floor(most) * S.part) / 100), 0), q = quote(f, buy ? n : -n), cash = x.cash + (buy ? -q.value - q.fee : q.value - q.fee);
		const after = (held(f) + (buy ? n : -n)) * price(f), whole = x.worth || 1;
		return { n: buy ? n : -n, html: `<dl class="lines"><dt>${buy ? "Cost" : "Value"} of the shares</dt><dd>${V(q.value, 2)}</dd><dt>Trading fee, 0.5%</dt><dd>${V(q.fee, 2)}</dd><dt>Your order moves the price</dt><dd>${signed(q.move, 2)}</dd><dt>Virtual cash after</dt><dd>${V(cash)}</dd><dt>Share of your worth</dt><dd>${pct((100 * held(f) * price(f)) / whole, 0)} to ${pct((100 * after) / whole, 0)}</dd></dl>` };
	}
	const controlCost = (f) => Math.max(D.shares / 2 + 1 - held(f), 0) * price(f) * (1 + D.premium);
	function shares() {
		const x = now();
		if (S.company === null || (x.off.includes(S.company) && !held(S.company))) S.company = +(Object.keys(x.held).find((f) => !mine(+f)) ?? companies()[0]?.f ?? 0);
		const f = S.company, shop = mine(f), listed = !x.off.includes(f), months = Math.min(D.prices.length, older(f) + 1), past = D.prices.slice(-Math.max(months, 2)).map((p) => p[f]);
		if (!held(f)) S.side = "buy";
		if (!listed) S.side = "sell";
		let top = 0, fall = 0;
		for (const p of past) { top = Math.max(top, p); fall = Math.min(fall, p / top - 1); }
		const o = order(), cost = controlCost(f);
		return `<div class="split"><section><h2>${D.names.length - x.off.length} listed companies</h2><div class="tools"><input id="find" type="search" placeholder="Find a company" aria-label="Find a company" value="${S.find.replace(/["&<]/g, "")}"><select id="sort" aria-label="Sort by">${[["value", "Your shares first"], ["year", "Best last year"], ["earn", "Most profit for the price"], ["debt", "Most debt"], ["control", "Cheapest to control"], ["name", "Name"]].map(([k, t]) => `<option value="${k}" ${S.sort === k ? "selected" : ""}>${t}</option>`).join("")}</select></div>
<div class="list" tabindex="0" role="region" aria-label="Listed companies"><table><thead><tr><th scope="col">Company</th><th scope="col">Price</th><th scope="col">One year</th><th scope="col" class="extra">Profit for the price</th><th scope="col" class="extra">Debt to own money</th></tr></thead><tbody id="rows">${rowsHtml()}</tbody></table></div>
<p class="quiet-text" style="margin-top:12px">${plural(x.off.length, "newer company", "newer companies")} can be bought after a year of their own accounts. No list order predicts which share will do best.</p></section>
<div><section class="glass" id="company"><div class="heading"><h2>${D.names[f]}</h2><span class="money">${P(price(f))} a share</span></div>
${chart([{ as: "you", data: past }], { height: 130, ends: [`${past.length - 1} months ago`, "Now"], unit: (v) => comma(v, v < 10 ? 2 : 0), label: `Share price of ${D.names[f]} over ${past.length - 1} months, now ${P(price(f))}` })}
<p>In this time it fell as much as ${pct(-100 * fall, 0)} below an earlier high. It can fall further, or fail.</p>
${shop ? `<p>You hold ${pct((100 * held(f)) / D.shares, 1)}. Selling below half would cost you control.</p><a href="#shop" data-shop="${f}">Run the shop</a>` : ""}
<div class="pair-buttons" role="group" aria-label="Buy or sell"><button data-side="buy" aria-pressed="${S.side === "buy"}" ${listed ? "" : "disabled"}>Buy</button><button data-side="sell" aria-pressed="${S.side === "sell"}" ${held(f) ? "" : "disabled"}>Sell</button></div>
<div class="field" style="margin:16px 0 0"><label for="part">Number of shares <output id="count">${comma(o.n)}</output></label><input id="part" type="range" min="1" max="100" value="${S.part}"></div>
<div id="order">${o.html}</div><button class="main wide" id="trade" ${o.n ? "" : "disabled"}>${S.side === "buy" ? "Buy" : "Sell"} virtual shares</button></section>
${shop || !listed ? "" : `<section><h2>Or run the whole shop</h2><p>Just over half of ${D.names[f]} costs ${V(cost)}. That includes 14% above the share price, because owners ask more for control. You then decide its prices, pay and workers.</p><button id="control" ${cost > x.cash ? "disabled" : ""}>Buy control for ${V(cost)}</button>${cost > x.cash ? `<p class="quiet-text">You are ${V(cost - x.cash)} short.</p>` : ""}</section>`}
<section><h2>Or spread it over every company</h2><p>An equal split of all listed shares is the standard to beat. It lowers the harm when one company fails, but not when all shares fall together.</p><button id="split" ${x.cash < 1 ? "disabled" : ""}>Split ${V(x.cash)} equally</button></section></div></div>`;
	}

	/* --- Homes --- */
	const monthly = (debt, rate, months) => (debt <= 0 ? 0 : rate < 1e-9 ? debt / months : (debt * rate) / 12 / (1 - (1 + rate / 12) ** -months));
	const chosen = () => now().sale.find((h) => h.k === S.home) || now().sale[0];
	function deal() {
		const x = now(), h = chosen();
		if (!h) return "";
		const loan = (h.loan * S.loan) / 100, own = h.price - loan, pay = monthly(loan, x.mortgage_rate, 300), left = h.price * 0.9 - loan, full = x.own.length >= D.most_homes;
		return `<dl class="lines"><dt>Loan</dt><dd>${V(loan)}</dd><dt>You pay now</dt><dd class="${own > x.cash ? "minus" : ""}">${V(own)}</dd><dt>Loan payment a month, 25 years at ${pct(100 * x.mortgage_rate)}</dt><dd>${V(pay)}</dd><dt>Usual rent for this quality</dt><dd>${V(h.rent)}</dd><dt>Left each month</dt><dd>${V(h.rent - pay)}</dd><dt>If its price fell 10%, your own money in it would change by</dt><dd class="minus">−${comma((100 * (own - left)) / own, 0)}%</dd></dl>
${h.loan ? "" : `<p class="warning">Its bank isn't lending now, so you would pay all of it.</p>`}${own > x.cash ? `<p class="warning">You are ${V(own - x.cash)} short. You have ${V(x.cash)}.</p>` : ""}${full ? `<p class="warning">You own the most homes one player can have.</p>` : ""}<button class="main wide" id="buy-home" ${own > x.cash || full ? "disabled" : ""}>Buy this virtual home</button>`;
	}
	function homes() {
		const x = now(), levels = span("home_price", 48).map((v, _, a) => (100 * v) / a[0]), h = chosen();
		return `<div class="split even"><div><section><h2>${x.own.length ? `You own ${x.own.length} of at most ${D.most_homes} homes` : "You don't own a home yet"}</h2>${x.own.map((o) => { const due = monthly(o.loan, x.mortgage_rate, o.months_left); return `<div class="home-plate"><small>${o.rent ? "Let to a tenant" : "Empty, looking for a tenant"}, worth now</small><p class="big money">${V(o.value)}</p><dl class="lines"><dt>Loan left</dt><dd>${V(o.loan)}</dd><dt>Yours after the loan</dt><dd>${V(o.value - o.loan)}</dd><dt>Rent this month</dt><dd>${V(o.rent)}</dd><dt>Loan payment</dt><dd>${V(due)}</dd>${o.missed ? `<dt>Payments missed in a row</dt><dd>${o.missed} of 12</dd>` : ""}</dl>${o.ask ? `<p>For sale at ${V(o.ask)} for ${plural(o.listed, "month")}. The agent lowers the price if nobody comes.</p><button data-keep="${o.k}">Take it off the market</button>` : `<button data-sell="${o.k}">Put it up for sale</button>`}</div>`; }).join("")}
<p class="quiet-text" style="margin-top:14px">If you miss 12 payments in a row, the bank takes the home. Payments you miss because of real bills are put off for free and never count.</p></section>
<section><h2>Home prices ${levels.at(-1) < 100 ? "fell" : "rose"} ${comma(levels.at(-1) - 100, 0)}% in ${levels.length - 1} months</h2>${chart([{ as: "you", data: levels }], { height: 150, ends: ["Then, 100", "Now"], label: `Home price index from 100 to ${comma(levels.at(-1))}` })}</section></div>
<section class="glass"><h2>For sale now</h2>${h ? `<div class="sales">${x.sale.map((o) => `<button data-home="${o.k}" aria-pressed="${o === h}"><span>${V(o.price)}</span><small>Rent about ${V(o.rent)}, for sale ${plural(o.months, "month")}</small></button>`).join("")}</div>${h.loan ? `<div class="field" style="margin:16px 0 0"><label for="loan">Share of the largest loan the bank offers</label><input id="loan" type="range" min="0" max="100" value="${S.loan}"></div>` : ""}<div id="deal">${deal()}</div><p class="quiet-text" style="margin-top:14px">Upkeep, tax and agent fees are not in this version, so letting looks a little better than it should.</p>` : "<p>No home is for sale this month.</p>"}</section></div>`;
	}

	/* --- Shop --- */
	const PRICES = { auto: "Automatic", "1.05": "5% above cost", "1.1": "10% above cost", "1.2": "20% above cost", "1.3": "30% above cost", "1.4": "40% above cost", "1.6": "60% above cost", "0.95": "5% below cost" };
	const PAYS = { auto: "Automatic", "0.9": "10% below average", "1": "Average", "1.1": "10% above average", "1.2": "20% above average" };
	const KEEPS = { "0": "None extra", "0.5": "Half", "1": "All" };
	const NUMBERS = Object.fromEntries([["auto", "Automatic"], ...Array.from({ length: 20 }, (_, i) => [String(i + 1), String(i + 1)])]);
	const options = (list, on) => Object.entries(list).map(([k, t]) => `<option value="${k}" ${k === on ? "selected" : ""}>${t}</option>`).join("");
	const text = (v) => (v === null ? "auto" : String(v));
	const decided = (s) => ({ price: text(s.decided.price), pay: text(s.decided.pay), staff: text(s.decided.staff), places: text(s.decided.work_places), keep: String(s.decided.keep_profit) });
	function shop() {
		const all = now().shops, s = all.find((o) => o.id === S.shop) || all[0];
		if (!s) return `<section><h2>You don't run a shop yet</h2><p>You can buy control of any listed company. The cheapest now costs ${V(Math.min(...D.names.map((_, f) => (now().off.includes(f) ? Infinity : controlCost(f)))))}. A cheap one is often small, in debt or losing money.</p><a href="#shares" id="cheapest">See the cheapest to control</a></section>`;
		if (S.shop !== s.id || !S.choice) { S.shop = s.id; S.choice = decided(s); }
		const c = S.choice, got = s.profits.filter((p) => p !== null), top = Math.max(...got, 0), low = Math.min(...got, 0), size = top - low || 1;
		return `${all.length > 1 ? `<div class="tabs" role="group" aria-label="Your shops">${all.map((o) => `<button data-shop="${o.id}" aria-pressed="${o === s}">${D.names[o.id]}</button>`).join("")}</div>` : ""}<div class="split"><div><section><p class="label">${D.names[s.id]}, profit last month</p><p class="biggest money ${s.profit < 0 ? "minus" : ""}">${V(s.profit)}</p>
<div class="figures"><div><small>Sales</small><b>${V(s.income)}</b></div><div><small>Workers</small><b>${s.staff}</b><small>places for ${comma(s.places, 0)}</small></div><div><small>Shop loan</small><b>${V(s.loan)}</b></div><div><small>Cash in the shop</small><b>${V(s.cash)}</b></div></div></section>
${got.length ? `<section><h2>Profit in each month you have run it</h2><ul class="bars" role="img" aria-label="Monthly profit, between ${V(low)} and ${V(top)}">${got.slice(-60).map((p) => `<li><i class="${p < 0 ? "loss" : ""}" style="top:${(100 * (top - Math.max(p, 0))) / size}%;height:${(100 * Math.abs(p)) / size}%"></i></li>`).join("")}</ul><p class="quiet-text" style="margin-top:10px">Highest ${V(top)}, lowest ${V(low)}. The shop pays most of its profit to its owners, and you own ${pct((100 * held(s.id)) / D.shares, 1)}.</p></section>` : ""}</div>
<section class="glass"><h2>Your decisions as owner</h2>
<div class="field"><label for="shop-price">Price</label><select id="shop-price" data-choice="price">${options(PRICES, c.price)}</select><small id="price-note">${priceNote(s)}</small></div>
<div class="field"><label for="shop-pay">Pay</label><select id="shop-pay" data-choice="pay">${options(PAYS, c.pay)}</select><small>You pay ${V(s.pay)}. The average is ${V(s.average_pay)}.</small></div>
<div class="field"><label for="shop-staff">Workers</label><select id="shop-staff" data-choice="staff">${options(NUMBERS, c.staff)}</select><small>Hiring and letting people go takes time.</small></div>
<div class="field"><label for="shop-places">Machines, for this many workers</label><select id="shop-places" data-choice="places">${options(NUMBERS, c.places)}</select><small>Machines cost money and wear out. Workers without one can't produce.</small></div>
<div class="field"><label for="shop-keep">Profit kept in the shop</label><select id="shop-keep" data-choice="keep">${options(KEEPS, c.keep)}</select><small>Kept money can pay for machines or a bad month.</small></div>
<button class="main wide" id="decide">Use these decisions</button></section></div>${tryPrices(s)}`;
	}
	function tryPrices(s) {
		const test = D.tests[`price ${s.id}`], run = tester("Try five prices", { kind: "price", company: s.id });
		if (!test) return `<section><h2>Try a price on copies of your world first</h2><p>Five prices run for two years on 20 copies each, and every copy has its own luck. Your real game keeps its own future, so you get a range and not what will happen.</p>${run}</section>`;
		const t = ["auto", "1.05", "1.2", "1.4", "1.6"].map((k) => [k, test.cases[k]]), lo = Math.min(0, ...t.map(([, x]) => x.profit[0])), hi = Math.max(1, ...t.map(([, x]) => x.profit[2])), at = (v) => (100 * (v - lo)) / (hi - lo);
		return `<section><h2>What five prices did in copies of your world</h2><p>Shop profit over two years. The copies started in ${when(test.played)}, each with its own luck. Your real game keeps its own future.</p>
<ul class="ranges">${t.map(([k, x]) => `<li><span>${PRICES[k]}</span><div class="track" role="img" aria-label="${PRICES[k]}: middle ${V(x.profit[1])}, most copies between ${V(x.profit[0])} and ${V(x.profit[2])}"><s style="left:${at(0)}%"></s><i style="left:${at(x.profit[0])}%;width:${at(x.profit[2]) - at(x.profit[0])}%"></i><b style="left:${at(x.profit[1])}%"></b></div><small>Middle ${V(x.profit[1])}. The shop survived with you in control in ${x.kept} of ${x.copies}.</small></li>`).join("")}</ul>${run}
<p class="warn">Hypothetical, and only about this virtual economy. Real customers can react more or less strongly.</p></section>`;
	}
	const tester = (label, body) => (G.testing !== null ? `<div class="wait"><progress max="1" value="${G.testing}" aria-label="Test progress"></progress><button id="stop">Stop the test</button></div>` : `<button data-test='${JSON.stringify(body)}'>${label}</button>`);
	const priceNote = (s) => { const k = S.choice.price; return `${k === "auto" ? `Now ${P(s.price)}.` : `About ${P(s.cost * k)}.`} The usual price elsewhere is ${P(s.typical_price)}.`; };

	/* --- Economy --- */
	function economy() {
		const g = (c) => 100 * (series(c) / series(c, 12) - 1), sum = (c, back) => { let t = 0; for (let i = 0; i < 6; i++) t += series(c, back + i); return t; };
		const six = (c) => 100 * (sum(c, 0) / sum(c, 12) - 1), rate = 100 * series("policy_rate"), u = 100 * series("unemployment"), back = Math.min(D.played, 12), year = 100 * (D.market.at(-1) / D.market.at(-1 - back) - 1);
		const chain = [["Central bank rate", pct(rate), `${pct(100 * series("policy_rate", 12))} a year ago`], ["Machines bought", signed(six("investment"), 0), "last 6 months, on a year"], ["People out of work", pct(u), `${pct(100 * series("unemployment", 12))} a year ago`], ["Goods made", signed(six("output"), 1), "last 6 months, on a year"], ["Shop prices", signed(g("price"), 1), "in one year"], ["All shares", signed(year, 0), back === 12 ? "in one year" : "since you started"]];
		const small = [["Out of work", "unemployment", 100, (v) => pct(v, 0), pct(u)], ["Central bank rate", "policy_rate", 100, (v) => pct(v, 1), pct(rate)], ["Goods made, a month", "output", 1, (v) => comma(v / 1000, 0) + "k", comma(series("output") / 1000, 1) + "k"]];
		const n = now().banks_not_lending, news = [...D.news].reverse();
		return `<section><h2>How one thing leads to another</h2><ol class="chain" style="list-style:none;padding:0">${chain.map(([t, v, s]) => `<li><small>${t}</small><b>${v}</b><small>${s}</small></li>`).join("")}</ol><p class="quiet-text">Dearer loans mean fewer machines, which means less work, lower wages, fewer sales and lower profits. In our tests, higher rates clearly lowered machine buying, but not always output.</p></section>
<section><div class="small-charts">${small.map(([t, c, k, unit, v]) => `<div><h3>${t}<b>${v}</b></h3>${chart([{ as: "you", data: span(c, 36).map((x) => x * k) }], { height: 110, ends: [`${span(c, 36).length - 1} months ago`, "Now"], unit, label: `${t}, now ${v}` })}</div>`).join("")}</div></section>
<div class="split"><section><h2>The last 12 months</h2><ul class="months">${!news.length ? "<li><span>Play a month to see its news.</span></li>" : news.map(([m, list]) => `<li><small>${when(m)}</small><span>${list.length ? list.map((e) => `<b>${e[1]}</b><small style="display:block;font-size:14px;margin-bottom:6px">${e[2]}</small>`).join("") : "A quiet month"}</span></li>`).join("")}</ul></section>
<section class="glass"><h2>Banks</h2><p class="biggest" style="font-size:36px">${now().banks - n} of ${now().banks} lending</p><p>A bank stops lending when its own capital is too thin. If one fails, its losses can spread to banks that lent to it.</p><h2>Loans</h2><dl class="lines"><dt>Home loan rate</dt><dd>${pct(100 * now().mortgage_rate)}</dd><dt>Usual business loan rate</dt><dd>${pct(100 * series("loan_rate"))}</dd></dl></section></div>`;
	}

	/* --- What if --- */
	const CAUSES = { "dearer money": ["Dearer money", "The central bank adds 2 points to its rate"], "supply loss": ["Supply loss", "Every worker makes 10% less for two years"], "bank loss": ["Bank loss", "The largest bank loses all its capital"], "wary investors": ["Wary investors", "Investors ask 2 points more return"], "money handed out": ["Money handed out", "All deposits grow by 10%"], "faster ideas": ["Faster ideas", "Research succeeds 3 times as often"] };
	const SHOWS = { shares: ["All shares", (v) => signed(v, 0)], output: ["Goods made", (v) => signed(v, 0)], unemployment: ["Out of work", (v) => pct(v, 0)], prices: ["Shop prices", (v) => signed(v, 1)], homes: ["Home prices", (v) => signed(v, 0)], worth: ["Your virtual worth", (v) => V(v), (v) => `${comma(v / 1000)}k`] };
	function whatif() {
		const test = D.tests[S.cause], label = CAUSES[S.cause][0];
		const fault = { "supply loss": " Known fault: here a supply loss puts more people in work. In real economies it often does the opposite.", "faster ideas": " No research supports the size or timing of this one." }[S.cause] || "";
		const top = `<section><p>Change one cause in copies of your world. Everyone then reacts by the same rules as always. Your own game does not change.</p>
<div class="picks" role="group" aria-label="Cause to change">${Object.entries(CAUSES).map(([k, [t, s]]) => `<button data-cause="${k}" aria-pressed="${k === S.cause}">${t}<small>${s}</small></button>`).join("")}</div></section>`;
		const run = tester(test ? "Run it again from this month" : `Test ${label.toLowerCase()}`, { kind: "cause", cause: S.cause });
		if (!test) return `${top}<section><h2>${label}</h2><p>20 copies with the change and 20 without it, for two years, each with its own luck. This can take up to a minute or two.</p>${run}<p class="warn">Hypothetical. The size of the cause is our own choice.${fault}</p></section>`;
		const x = test.cases[S.cause], base = test.cases[""], [title, unit, short] = SHOWS[S.shows], end = (d, i) => unit(d[S.shows][i].at(-1));
		const same = x[S.shows][1].at(-1) >= base[S.shows][0].at(-1) && x[S.shows][1].at(-1) <= base[S.shows][2].at(-1);
		return `${top}
<div class="split"><section class="glass"><div class="tabs" role="group" aria-label="Result to show" style="flex-wrap:wrap;gap:4px 20px">${Object.entries(SHOWS).map(([k, [t]]) => `<button data-shows="${k}" aria-pressed="${k === S.shows}" style="font-size:15px">${t}</button>`).join("")}</div>
${keys([["var(--violet-light)", `${label}, middle of ${x.copies} copies`], ["rgb(183 155 255 / 40%)", "8 in 10 copies"], ["#cfd5da", `No change, middle of ${base.copies} copies`]])}
${chart([{ as: "base", data: base[S.shows][1] }, { as: "you", data: x[S.shows][1] }], { height: 260, band: [x[S.shows][0], x[S.shows][2]], ends: ["Start", "One year", "Two years"], unit: short || unit, label: `${title} after two years: ${end(x, 1)} with ${label.toLowerCase()}, ${end(base, 1)} without` })}</section>
<section><h2>After two years</h2><dl class="lines" style="grid-template-columns:1fr auto auto"><dt></dt><dd class="quiet-text">Changed</dd><dd class="quiet-text">Not changed</dd>${Object.entries(SHOWS).map(([k, [t, un]]) => `<dt style="grid-column:1">${t}</dt><dd>${un(x[k][1].at(-1))}</dd><dd class="quiet-text">${un(base[k][1].at(-1))}</dd>`).join("")}</dl>
<p>${same ? `For ${title.toLowerCase()}, the difference is within normal luck.` : `For ${title.toLowerCase()}, the difference is larger than most normal luck.`}</p>${run}</section></div>
<p class="warn">Hypothetical. The size of each cause is our own choice, and these copies start in ${when(test.played)}. Your worth assumes no new pay, bills or decisions. This says nothing about real markets.${fault}</p>`;
	}

	/* --- Dialogs --- */
	const box = $("#box");
	function open(html) {
		box.innerHTML = html;
		if (!box.open) box.showModal();
		$("[data-close]", box)?.focus();
	}
	const closing = `<button class="quiet" data-close>Close</button>`;
	let agreed = null;
	/* Large decisions are shown once more before they happen. */
	function confirm(title, html, label, action) {
		agreed = action;
		open(`<header><h2 id="box-title">${title}</h2>${closing}</header>${html}<div class="actions"><button data-close>Cancel</button><button class="main" id="agree">${label}</button></div>`);
	}
	function played() {
		const l = D.last, b = l.bridge, total = b.now - b.was;
		let level = 0, lo = 0, hi = 0;
		const steps = [...b.rows, ["Change", total]].map(([t, v], i, a) => { const from = i === a.length - 1 ? 0 : level; if (i < a.length - 1) level += v; lo = Math.min(lo, from, from + v); hi = Math.max(hi, from, from + v); return { t, v, from }; });
		const y = (v) => 20 + ((hi - v) / (hi - lo || 1)) * 144;
		open(`<header><h2 id="box-title">${l.months === 1 ? `${when(D.played - 1)} is over` : `${l.months} months have passed`}</h2>${closing}</header>
<p class="big">Your virtual worth ${Math.abs(total) < 0.5 ? "did not change" : `${total < 0 ? "fell" : "rose"} ${V(Math.abs(total))}`}</p>${l.months < l.asked ? "<p>The skip stopped early because something serious happened.</p>" : ""}
<ul class="falls">${steps.map((s) => { const a = y(Math.max(s.from, s.from + s.v)), c = y(Math.min(s.from, s.from + s.v)); return `<li><span style="top:${a - 18}px" class="${s.v < 0 ? "minus" : "plus"}">${s.v < 0 ? "−" : "+"}${comma(s.v)}</span><i style="top:${a}px;height:${Math.max(c - a, 2)}px;background:${s.t === "Change" ? "var(--violet)" : s.v < 0 ? "var(--coral)" : "var(--green)"}"></i><small>${s.t}</small></li>`; }).join("")}</ul>
<h3>What happened</h3><ul class="news">${l.events.map((e) => newsItem([e[0], e[1], [l.months > 1 ? `${when(e[3])}.` : "", e[2]].filter(Boolean).join(" ")])).join("") || "<li><span>A quiet month</span></li>"}</ul><div class="actions"><button class="main" data-close>Decide what to do next</button></div>`);
	}
	function linkBox() {
		const r = D.real, x = now();
		if (r.linked) {
			open(`<header><h2 id="box-title">From real life</h2>${closing}</header>
<p>Copies of income and bills arrive here from the finance app. Nothing goes back: the game cannot change a record or move real money.</p>
<dl class="lines"><dt>Income since you last played</dt><dd>+ RM ${comma(r.income, 2)}</dd><dt>Bills since you last played</dt><dd>${r.spent < 0 ? "+" : "−"} RM ${comma(r.spent, 2)}</dd><dt>Records received so far</dt><dd>${comma(r.received)}</dd><dt>Still waiting after large bills</dt><dd>${V(-x.sync_owed)}</dd></dl>
${G.waiting ? `<p>${G.waiting}</p>` : ""}<button id="check">Check for new records</button>
<h3>Each record counts once</h3><p>It counts when it arrives. If you play several virtual months before your next real pay, those months bring no pay.</p>
${LARGE}`);
			return;
		}
		open(`<header><h2 id="box-title">From real life</h2>${closing}</header>
<p>Everything in this world is made up, and your real records do not reach it. ${G.can_link ? "To play with copies of your real income and bills, make a new world under Your game." : "You can also play with copies of your real income and bills. Turn that on in the settings of My money, then make a new world."}</p>
<dl class="lines"><dt>Pay this month</dt><dd>+ RM ${comma(r.pay, 2)}</dd><dt>Bills this month</dt><dd>− RM ${comma(r.this_month, 2)}</dd><dt>Still waiting after large bills</dt><dd>${V(-x.sync_owed)}</dd></dl>
<h3>Add a made-up record</h3><form id="real" class="line-form"><label>Kind<select name="kind"><option value="expense">Real bill</option><option value="income">Real income</option></select></label><label>Amount in RM<input name="amount" type="number" min="0.01" max="1000000" step="0.01" required placeholder="5000"></label><button class="main">Add it</button></form>
${r.extras.length ? `<ul class="news">${[...r.extras].reverse().map(([id, m, k, a]) => `<li><span>${k === "income" ? "+" : "−"} RM ${comma(a, 2)}<small>${when(m)}</small></span><button class="quiet" data-remove="${id}">Remove</button></li>`).join("")}</ul>` : ""}
${LARGE}`);
	}
	const LARGE = `<h3>When a real bill is larger than your virtual cash</h3><p>The rest waits, with no interest and no penalty. Nothing is sold. Later income clears it first, and your score stays the same. Paying a real bill is never a mistake here.</p>`;
	const LINKED = `<form id="new-linked" class="stack"><p class="quiet-text">Your virtual cash comes from the income and spending you share. Real money stays where it is. RM1 counts as V1, and RM3,000 is about average pay in this world.</p><button class="main">Play with my shared records</button></form>`;
	const form = () => (G.can_link ? `${LINKED}<details><summary>Or play with made-up pay</summary>${FORM}</details>` : `${FORM}<p class="quiet-text">${framed ? `To play with copies of your own income and spending, first <a href="#settings">turn on sharing</a>.` : ""}</p>`);
	const FORM = `<form id="new" class="stack"><div class="line-form"><label>Pay each month, RM<input name="pay" type="number" min="0" max="1000000" step="0.01" value="3800" required></label><label>Usual bills each month, RM<input name="bills" type="number" min="0" max="1000000" step="0.01" value="1900" required></label><label>Savings to start with, RM<input name="start" type="number" min="0" max="1000000" step="0.01" value="0" required></label></div><p class="quiet-text">Use made-up amounts. RM1 of real money counts as V1, and RM3,000 is about average pay in this world. Bills vary a little from month to month.</p><button class="main">Make a new world</button></form>`;
	function menuBox() {
		open(`<header><h2 id="box-title">Your game</h2>${closing}</header><p>World ${D.seed}, ${when(D.played)}. It is saved on this computer after every action.</p>
${G.earlier ? `<h3>Your earlier game</h3><p>You can switch between the two at any time.</p><button id="swap">Open the earlier game</button>` : ""}
<h3>Start again in a new world</h3><p>${G.earlier ? "This game becomes the earlier one, and the current earlier game is deleted." : "This game is kept as your earlier game."}</p>${form()}`);
	}
	function welcome() {
		return `<div class="split"><section><h2>A virtual economy of your own</h2><p>1,000 households, about 100 companies, 950 homes and 8 banks act by rules from published research. Their prices, jobs and profits come out of what they do. You join as one more person, with virtual money.</p><p>It is a simplified world and has not been validated against real markets. Doing well here does not mean a strategy would work with real money.</p>${G.problem ? `<p class="warning">${G.problem}</p>` : ""}${G.earlier ? `<button id="swap">Open the earlier game</button>` : ""}</section><section class="glass"><h2>Start</h2>${form()}</section></div>`;
	}
	let timer;
	function say(message) {
		$("#message").textContent = message;
		clearTimeout(timer);
		timer = setTimeout(() => { $("#message").textContent = ""; }, 7000);
	}

	/* --- Drawing and events --- */
	const DRAW = { overview, shares, homes, shop, economy, whatif };
	function draw(fresh) {
		const ready = Boolean(D) && G.making === null, view = $("#view");
		for (const id of ["link", "menu", "year", "play"]) $(`#${id}`).hidden = !ready;
		$(".rail").innerHTML = ready ? Object.entries(VIEWS).map(([k, t]) => `<a href="#${k}" ${k === S.view ? 'aria-current="page"' : ""}>${icon(k === "homes" ? "home" : k)}<span>${t}</span></a>`).join("") : "";
		if (framed) $(".rail").insertAdjacentHTML("beforeend", `<a href="#money" class="to-money">${icon("money")}<span>My money</span></a>`);
		$("#clock").textContent = ready ? when(D.played) : "CapitalWorld";
		$("#note").textContent = !ready ? "" : G.changed ? "The rules of the economy were updated after this game began. It goes on under the new rules." : G.linked ? "A made-up world. Income and bills are copies from the finance app. Nothing here is a forecast or advice." : "A made-up world with made-up pay and bills. Nothing here is a forecast or advice.";
		if (!ready) {
			view.innerHTML = G.making !== null ? `<section><h2>Making your world</h2><p>30 years pass before you join, so that companies, homes and banks have a history. This takes about half a minute.</p><progress max="1" value="${G.making}" aria-label="Making your world"></progress></section>` : welcome();
			watch();
			return;
		}
		const list = $(".list"), scroll = list ? list.scrollTop : 0, id = document.activeElement?.closest?.("#view") && fresh !== true ? keyOf(document.activeElement) : null;
		view.innerHTML = DRAW[S.view]();
		if (fresh === true) { view.style.animation = "none"; void view.offsetWidth; view.style.animation = ""; } else {
			if ($(".list")) $(".list").scrollTop = scroll;
			if (id) $(id)?.focus({ preventScroll: true });
		}
		watch();
	}
	function keyOf(e) {
		if (e.id) return `#${e.id}`;
		const [k, v] = Object.entries(e.dataset)[0] || [];
		return k && k !== "test" ? `#view [data-${k}="${v}"]` : null;
	}
	/* While something runs in the background, only its progress bar changes. */
	let watching = false;
	async function watch() {
		if (watching || !G || (G.making === null && G.testing === null)) return;
		watching = true;
		try {
			for (;;) {
				await new Promise((r) => setTimeout(r, 400));
				const p = await ask("progress"), bar = $("#view progress");
				if (bar) bar.value = p.making ?? p.testing ?? 1;
				if (p.making === null && p.testing === null) {
					const made = G.making !== null;
					take(await ask("game"));
					if (made) { S.company = S.home = S.shop = S.choice = null; }
					if (p.failure) say(p.failure);
					break;
				}
			}
		} catch (error) { say(error.message); G.testing = null; }
		watching = false;
		draw();
	}
	function route() {
		const v = location.hash.slice(1);
		S.view = VIEWS[v] ? v : "overview";
		if (box.open) box.close();
		if (G) draw(true);
		scrollTo(0, 0);
	}
	const play = async (months) => { if (await decide("play", { months })) played(); };
	async function start(path, body) {
		try { await ask(path, body); if (box.open) box.close(); take(await ask("game")); draw(); } catch (error) { say(error.message); }
	}
	const CLICK = {
		play: () => play(1),
		year: () => play(12),
		link: linkBox,
		menu: menuBox,
		check: async () => { try { take(await ask("game")); draw(); linkBox(); } catch (error) { say(error.message); } },
		trade: () => decide("trade", { company: S.company, number: order().n }),
		split: () => confirm("Split your cash equally?", `<p>This buys the same amount in each of ${D.names.length - now().off.length} listed companies, for up to ${V(now().cash)}. The trading fee is 0.5%.</p>`, "Buy them all", () => decide("split")),
		control: () => { const f = S.company; confirm(`Buy control of ${D.names[f]}?`, `<p>You pay ${V(controlCost(f))} from ${V(now().cash)}. If the shop fails, you lose all of it. In our tests, about 4 in 10 shops lost their owner money over ten years.</p>`, "Buy control", async () => { if (await decide("control", { company: f })) { S.shop = f; S.choice = null; location.hash = "shop"; } }); },
		"buy-home": () => { const h = chosen(), loan = (h.loan * S.loan) / 100; confirm("Buy this virtual home?", `<p>It costs ${V(h.price)}. You pay ${V(h.price - loan)} now and borrow ${V(loan)}, with payments of ${V(monthly(loan, now().mortgage_rate, 300))} a month. The rate can change.</p>`, "Buy this home", () => decide("home/buy", { home: h.k, part: h.loan ? S.loan : 0 })); },
		decide: async () => { const c = S.choice, n = (v) => (v === "auto" ? null : +v); await decide("shop", { company: S.shop, price: n(c.price), pay: n(c.pay), staff: n(c.staff), places: n(c.places), keep: +c.keep }); },
		stop: () => start("test/stop", {}),
		swap: async () => { try { take(await ask("swap", {})); S.company = S.home = S.shop = S.choice = null; box.close(); draw(true); } catch (error) { say(error.message); } },
		agree: () => { const action = agreed; agreed = null; box.close(); action?.(); },
	};
	document.addEventListener("click", (e) => {
		const link = e.target.closest("a"), b = e.target.closest("button"), to = link?.getAttribute("href");
		if (framed && (to === "#money" || to === "#settings")) { e.preventDefault(); parent.postMessage(to.slice(1), "*"); return; }
		if (link?.dataset.shop) { S.shop = +link.dataset.shop; S.choice = null; }
		if (link?.id === "cheapest") { S.sort = "control"; S.find = ""; S.company = companies()[0].f; S.side = "buy"; }
		if (!b || b.disabled) return;
		const d = b.dataset;
		if ("close" in d) box.close();
		else if (CLICK[b.id]) CLICK[b.id]();
		else if (d.company) { S.company = +d.company; S.side = "buy"; draw(); if (innerWidth <= 980) $("#company").scrollIntoView({ block: "start" }); }
		else if (d.side) { S.side = d.side; draw(); }
		else if (d.home) { S.home = +d.home; draw(); }
		else if (d.sell) decide("home/sell", { home: +d.sell });
		else if (d.keep) decide("home/keep", { home: +d.keep });
		else if (d.shop) { S.shop = +d.shop; S.choice = null; draw(); }
		else if (d.cause) { S.cause = d.cause; draw(); }
		else if (d.shows) { S.shows = d.shows; draw(); }
		else if (d.test) start("test", { revision: D.revision, ...JSON.parse(d.test) });
		else if (d.remove) decide("real/remove", { name: d.remove }).then((s) => s && linkBox());
	});
	document.addEventListener("submit", (e) => {
		e.preventDefault();
		const f = new FormData(e.target), sen = (k) => Math.round(f.get(k) * 100);
		if (e.target.id === "real") decide("real", { kind: f.get("kind"), amount: sen("amount") }).then((s) => s && linkBox());
		if (e.target.id === "new-linked") start("new", { linked: true });
		if (e.target.id === "new") start("new", { pay: sen("pay"), bills: sen("bills"), start: sen("start") });
	});
	document.addEventListener("input", (e) => {
		const t = e.target;
		if (t.id === "find") { S.find = t.value; $("#rows").innerHTML = rowsHtml(); }
		if (t.id === "part") { S.part = +t.value; const o = order(); $("#order").innerHTML = o.html; $("#count").textContent = comma(o.n); $("#trade").disabled = !o.n; }
		if (t.id === "loan") { S.loan = +t.value; $("#deal").innerHTML = deal(); }
	});
	document.addEventListener("change", (e) => {
		if (e.target.id === "sort") { S.sort = e.target.value; $("#rows").innerHTML = rowsHtml(); }
		if (e.target.dataset.choice) { S.choice[e.target.dataset.choice] = e.target.value; $("#price-note").textContent = priceNote(mine(S.shop)); }
	});
	box.addEventListener("click", (e) => { if (e.target === box) box.close(); });
	addEventListener("hashchange", route);
	addEventListener("message", (e) => {                    // new records may have arrived meanwhile
		if (framed && e.source === parent && e.data === "shown" && G && !box.open && !busy) ask("game").then((s) => { take(s); draw(); }).catch((error) => say(error.message));
	});
	ask("game").then((s) => { take(s); route(); }).catch((error) => { $("#view").innerHTML = "<p></p>"; $("#view p").textContent = error.message; });
}
