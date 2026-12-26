import type { Account, Category, Kind, Setup } from "./api";

/** What a typed sentence such as "Lunch RM12.50 e-wallet" says. Empty means it did not say. */
export interface Quick {
	kind: Kind;
	amount: string;
	from: string;
	to: string;
	category: string;
	date: string;
	note: string;
}

// Fixed word rules, checked in order. A rule counts only while its category exists and is not hidden.
const WORDS: Record<Category["kind"], [string, RegExp][]> = {
	expense: [
		["Loan interest", /\bloan interest\b/],
		[
			"Groceries",
			/\b(grocer\w*|supermarket|weekly shop|market|vegetables|milk|rice)\b/,
		],
		[
			"Food",
			/\b(food|lunch|dinner|breakfast|supper|brunch|coffee|tea|teh|kopi|meal|restaurant|nasi|roti|mee|snacks?)\b/,
		],
		[
			"Transport",
			/\b(transport|fuel|petrol|diesel|grab|taxi|bus|train|lrt|mrt|parking|toll|car wash)\b/,
		],
		["Housing", /\b(rent|housing|mortgage)\b/],
		[
			"Utilities",
			/\b(electric\w*|water bill|internet|wi-?fi|phone bill|mobile bill|utilit\w*|gas bill)\b/,
		],
		[
			"Health",
			/\b(doctor|clinic|dentist|pharmacy|medicine|hospital|health|gym)\b/,
		],
		["Education", /\b(tuition|course|school|books?|exam|class)\b/],
		["Insurance", /\b(insurance|takaful)\b/],
		["Family", /\b(family|parents?|mum|mom|dad|kids?|child\w*)\b/],
		["Shopping", /\b(shopping|clothes|shoes|shirt|bag|shopee|lazada)\b/],
		[
			"Leisure",
			/\b(movies?|cinema|games?|netflix|spotify|hotel|holiday|trip|concert)\b/,
		],
		["Fees", /\bfees?\b/],
	],
	income: [
		["Salary", /\b(salary|payday|wages?|paycheck|bonus)\b/],
		["Interest and dividends", /\b(dividends?|interest received)\b/],
		["Gifts", /\b(gift from|angpow|ang pow)\b/],
		["Business", /\b(client|invoice|freelance)\b/],
		["Other", /\b(received|refund from|sold)\b/],
	],
};
const TYPE_WORDS: [Account["type"], RegExp][] = [
	["ewallet", /\be-?wallet\b/g],
	["card", /\b(credit card|card)\b/g],
	["savings", /\bsavings?\b/g],
	["loan", /\bloan\b/g],
	["cash", /\bcash\b/g],
	["bank", /\bbank\b/g],
];
const MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split(" ");
const literal = (text: string) => text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const two = (n: number) => String(n).padStart(2, "0");

export function shiftDay(date: string, by: number): string {
	const day = new Date(`${date}T00:00:00Z`);
	day.setUTCDate(day.getUTCDate() + by);
	return day.toISOString().slice(0, 10);
}

/** The latest real date with this day and month that is not in the future. */
function lately(today: string, day: number, month: number): string {
	for (const year of [
		Number(today.slice(0, 4)),
		Number(today.slice(0, 4)) - 1,
	]) {
		const date = `${year}-${two(month)}-${two(day)}`;
		const real = new Date(`${date}T00:00:00Z`);
		if (
			date <= today &&
			!Number.isNaN(real.getTime()) &&
			real.toISOString().startsWith(date)
		)
			return date;
	}
	return "";
}

export function readQuick(typed: string, setup: Setup): Quick {
	// Each part found is blanked out with the same length, so positions keep matching `typed`.
	let rest = typed.toLowerCase();
	if (rest.length !== typed.length) rest = typed;
	const blank = (at: number, length: number) => {
		rest = rest.slice(0, at) + "\0".repeat(length) + rest.slice(at + length);
	};

	let date = setup.today;
	const when =
		/\b(?:on )?(?:(today)|(yesterday)|(\d{1,2}) (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*|(\d{1,2})\/(\d{1,2}))\b/.exec(
			rest,
		);
	if (when) {
		const [, , yesterday, day, name, d, m] = when;
		if (yesterday) date = shiftDay(setup.today, -1);
		else if (day)
			date = lately(setup.today, Number(day), MONTHS.indexOf(name) + 1);
		else if (d) date = lately(setup.today, Number(d), Number(m));
		blank(when.index, when[0].length);
	}

	const open = setup.accounts.filter((a) => !a.archived);
	const hits: { at: number; id: string }[] = [];
	const find = (pattern: RegExp, id: string) => {
		for (const hit of rest.matchAll(pattern)) {
			if (hits.some((h) => h.id === id)) return;
			hits.push({ at: hit.index, id });
			blank(hit.index, hit[0].length);
		}
	};
	const names = [...open].sort((a, b) => b.name.length - a.name.length);
	for (const a of names)
		find(
			new RegExp(
				`(?<![\\p{L}\\d])${literal(a.name.toLowerCase())}(?![\\p{L}\\d])`,
				"gu",
			),
			String(a.id),
		);
	// A word for the type works while only one account has that type.
	for (const [type, pattern] of TYPE_WORDS) {
		const same = open.filter((a) => a.type === type);
		if (same.length === 1) find(pattern, String(same[0].id));
	}
	hits.sort((a, b) => a.at - b.at);

	const money =
		/\brm ?(\d[\d,]*(?:\.\d+)?)/.exec(rest) ??
		/(?<![\p{L}\d.])(\d[\d,]*(?:\.\d+)?)(?![\p{L}\d])/u.exec(rest);
	if (money) blank(money.index, money[0].length);

	const account = (id: string) => open.find((a) => String(a.id) === id);
	const debt = hits.find((h) => account(h.id)?.type === "loan");
	const bill = /\bbill\b/.test(rest)
		? hits.find((h) => account(h.id)?.type === "card")
		: undefined;
	const into = debt ?? bill;
	const joined = hits.find((h) =>
		/\b(to|into)[\s\0]*$/.test(rest.slice(0, h.at)),
	);
	const moves =
		into ||
		/\b(transfer|top[ -]?up|withdr[ae]w\w*|move|pay off)\b/.test(rest) ||
		(hits.length > 1 && joined);

	const visible = (kind: Category["kind"], name: string) =>
		setup.categories.find(
			(c) => c.kind === kind && c.name === name && !c.archived,
		);
	const pick = (kind: Category["kind"]) => {
		const own = setup.categories
			.filter((c) => c.kind === kind && !c.archived && c.name !== "Other")
			.sort((a, b) => b.name.length - a.name.length)
			.find((c) =>
				new RegExp(
					`(?<![\\p{L}\\d])${literal(c.name.toLowerCase())}(?![\\p{L}\\d])`,
					"u",
				).test(rest),
			);
		if (own) return own;
		for (const [name, pattern] of WORDS[kind])
			if (pattern.test(rest)) {
				const found = visible(kind, name);
				if (found) return found;
			}
	};
	const earned = moves ? undefined : pick("income");
	const spent = moves || earned ? undefined : pick("expense");

	let from = hits[0]?.id ?? "";
	let to = "";
	if (moves) {
		const target =
			into ??
			joined ??
			hits[1] ??
			(/\btop[ -]?up\b/.test(rest) || (/\bwithdr/.test(rest) && hits.length)
				? hits[0]
				: undefined);
		to = target?.id ?? "";
		// With one bank account, money that moves elsewhere most likely left it. The form shows this choice.
		const banks = open.filter((a) => a.type === "bank");
		from =
			hits.find((h) => h !== target)?.id ??
			(to && banks.length === 1 && String(banks[0].id) !== to
				? String(banks[0].id)
				: "");
	}
	// What is left over is the note, without the joining words around the parts taken out.
	const note = typed
		.split("")
		.map((c, i) => (rest[i] === "\0" ? "\0" : c))
		.join("")
		.replace(/\0+/g, " \0 ")
		.replace(/\b(from|with|using|via|by|to|into|in|for|rm)\s+(?=\0)/gi, " ")
		.replace(/[\0\s]+/g, " ")
		.trim()
		.slice(0, 300);
	return {
		kind: moves ? "transfer" : earned ? "income" : "expense",
		amount: money?.[1] ?? "",
		from,
		to,
		category: String((earned ?? spent)?.id ?? ""),
		date,
		note: note && note[0].toUpperCase() + note.slice(1),
	};
}
