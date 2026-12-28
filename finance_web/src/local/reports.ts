/** Read-only questions about the records. The same as finance/reports.py on the PC. */
import { type Book, by, plainName } from "./changes";
import { pad, shift } from "./days";
import { type EntryRow, entries, moves } from "./ledger";

/** A refund is reported with its purchase, so it lowers the month the money was spent in. */
type Reported = EntryRow & {
	report_date: string;
	original_note: string | null;
};

function reported(book: Book): Reported[] {
	const all = entries(book);
	return [...all.values()].map((e) => {
		const original = e.refund_of ? all.get(e.refund_of) : undefined;
		return {
			...e,
			report_date: original?.date ?? e.date,
			original_note: original?.note ?? null,
		};
	});
}

const income = (e: EntryRow) => (e.kind === "income" ? e.amount_sen : 0);
const spent = (e: EntryRow) =>
	e.kind === "expense"
		? e.amount_sen
		: e.kind === "refund"
			? -e.amount_sen
			: e.fee_sen;
const sum = <T>(rows: T[], of: (row: T) => number) =>
	rows.reduce((n, r) => n + of(r), 0);

export interface Filter {
	start?: string;
	end?: string;
	category?: number;
	account?: number;
	kind?: string;
	text?: string;
	limit?: number;
	offset?: number;
}

export function list(book: Book, f: Filter) {
	const text = plainName(f.text ?? "");
	const found = reported(book)
		.filter(
			(e) =>
				e.report_date >= (f.start ?? "") &&
				e.report_date <= (f.end ?? "9999") &&
				(f.category === undefined || e.category_id === f.category) &&
				(f.account === undefined ||
					e.account_id === f.account ||
					e.to_account_id === f.account) &&
				(!f.kind || e.kind === f.kind) &&
				(!text ||
					plainName(`${e.note} ${e.original_note ?? ""}`).includes(text)),
		)
		.sort(
			by(
				(e) => e.refund_of ?? e.entry_id,
				(e) => e.kind === "refund",
				(e) => e.date,
				(e) => e.entry_id,
			),
		)
		.sort((a, b) => by<Reported>((e) => e.report_date)(b, a));
	const offset = f.offset ?? 0;
	return {
		count: found.length,
		income_sen: sum(found, income),
		spent_sen: sum(found, spent),
		entries: found.slice(offset, offset + (f.limit ?? 100)),
	};
}

export function months(book: Book, year: number) {
	const rows = reported(book);
	return Array.from({ length: 12 }, (_, i) => {
		const month = `${pad(year, 4)}-${pad(i + 1)}`;
		const mine = rows.filter((e) => e.report_date.startsWith(month));
		return {
			month,
			income_sen: sum(mine, income),
			spent_sen: sum(mine, spent),
		};
	});
}

/** Accounts or categories in the order they were added. */
export const table = (book: Book, name: "account" | "category") =>
	book
		.all(name)
		.map(([uid]) => {
			const { data } = book.top(name, uid);
			return {
				...data,
				id: book.number(name, uid),
				name: book.name(name, uid),
				archived: data.archived as number,
			};
		})
		.sort(by((r) => r.id)) as {
		id: number;
		name: string;
		archived: number;
		kind?: string;
		type?: string;
	}[];

export function budgets(book: Book, month: string) {
	const rows = reported(book).filter(
		(e) => e.report_date.startsWith(month) && e.kind !== "income",
	);
	const limits = book.all("budget").map(([item]) => {
		const [uid, from] = item.split("|");
		return {
			id: book.number("category", uid),
			from,
			limit: book.top("budget", item).data.limit_sen as number | null,
		};
	});
	return table(book, "category")
		.filter((c) => c.kind === "expense")
		.map((c) => ({
			id: c.id,
			name: c.name,
			archived: c.archived,
			limit_sen:
				limits
					.filter((l) => l.id === c.id && l.from <= month)
					.sort(by((l) => l.from))
					.at(-1)?.limit ?? null,
			spent_sen: sum(
				rows.filter((e) => e.category_id === c.id),
				spent,
			),
		}))
		.filter((c) => !c.archived || c.spent_sen);
}

const bump = <K>(map: Map<K, number>, key: K, sen: number) =>
	map.set(key, (map.get(key) ?? 0) + sen);

/** Change in all accounts = net + starting balances + adjustments + refund timing. */
export function statement(book: Book, month: string) {
	const lines = {
		income: new Map<number, number>(),
		spending: new Map<number, number>(),
	};
	const start = new Map<number, number>();
	const change = new Map<number, number>();
	const other = { opening_sen: 0, adjustment_sen: 0, refund_timing_sen: 0 };
	for (const e of reported(book)) {
		const arrived = e.date.slice(0, 7);
		const counted = e.report_date.slice(0, 7);
		if (arrived <= month)
			for (const [account, sen] of moves(e))
				if (sen) bump(arrived === month ? change : start, account, sen);
		if (e.kind === "opening" && arrived === month)
			other.opening_sen += e.amount_sen;
		if (e.kind === "adjustment" && arrived === month)
			other.adjustment_sen += e.amount_sen;
		if (e.kind === "refund")
			other.refund_timing_sen +=
				e.amount_sen * (Number(arrived === month) - Number(counted === month));
		if (counted !== month || e.category_id === null) continue;
		if (e.kind === "income") bump(lines.income, e.category_id, e.amount_sen);
		else if (e.kind !== "transfer" || e.fee_sen)
			bump(lines.spending, e.category_id, spent(e));
	}
	const names = new Map(table(book, "category").map((c) => [c.id, c.name]));
	const listed = (found: Map<number, number>) =>
		[...found]
			.sort(
				by(
					([, sen]) => -sen,
					([id]) => names.get(id) ?? "",
					([id]) => id,
				),
			)
			.map(([id, sen]) => ({ name: names.get(id) ?? "", sen }));
	const income = sum([...lines.income.values()], (n) => n);
	const spending = sum([...lines.spending.values()], (n) => n);
	return {
		month,
		income: listed(lines.income),
		spending: listed(lines.spending),
		income_sen: income,
		spent_sen: spending,
		net_sen: income - spending,
		accounts: table(book, "account")
			.map((a) => {
				const before = start.get(a.id) ?? 0;
				return {
					id: a.id,
					name: a.name,
					start_sen: before,
					end_sen: before + (change.get(a.id) ?? 0),
				};
			})
			.filter((a) => a.start_sen || a.end_sen),
		change_sen: sum([...change.values()], (n) => n),
		...other,
	};
}

/** Each account's balance at the end of every day since three months before this one, and this month's spending. */
export function trends(book: Book, today: string) {
	const month = today.slice(0, 7);
	const [y, m] = month.split("-").map(Number);
	const back = new Date(Date.UTC(y, m - 4, 1)).toISOString().slice(0, 10);
	const rows = reported(book);
	const opened =
		rows
			.filter((e) => e.kind === "opening")
			.map((e) => e.date)
			.sort()[0] ?? today;
	const latest = opened > back ? opened : back;
	const first = latest < today ? latest : today;
	const days: string[] = [];
	for (let d = first; d <= today; d = shift(d, 1)) days.push(d);
	const at = new Map(days.map((d, i) => [d, i]));
	const lines = new Map(
		table(book, "account").map((a) => [
			a.id,
			new Array<number>(days.length).fill(0),
		]),
	);
	const daily = new Map<string, number>();
	for (const e of rows) {
		for (const [account, sen] of moves(e)) {
			const line = lines.get(account);
			const i = e.date < first ? 0 : at.get(e.date);
			if (line && i !== undefined) line[i] += sen;
		}
		if (e.report_date.startsWith(month)) bump(daily, e.report_date, spent(e));
	}
	for (const line of lines.values())
		for (let i = 1; i < line.length; i++) line[i] += line[i - 1];
	return {
		first,
		balances: Object.fromEntries(lines),
		spent: Object.fromEntries([...daily].filter(([, sen]) => sen)),
	};
}
