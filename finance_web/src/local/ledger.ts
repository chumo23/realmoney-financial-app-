/** Posting rules. The same as finance/ledger.py and finance/records.py on the PC. */
import type { Book, Data } from "./changes";
import { plainName, Refused } from "./changes";
import { real } from "./days";

export const MAX_SEN = 10 ** 12;

export interface EntryRow {
	entry_id: string;
	version: number;
	deleted: number;
	recorded_at: string;
	kind: string;
	date: string;
	amount_sen: number;
	account_id: number;
	to_account_id: number | null;
	category_id: number | null;
	fee_sen: number;
	refund_of: string | null;
	note: string;
}
export type Draft = Omit<EntryRow, "version" | "deleted" | "recorded_at">;
export const BLANK = {
	to_account_id: null,
	category_id: null,
	fee_sen: 0,
	refund_of: null,
	note: "",
};
const FIELDS = [
	"kind",
	"date",
	"amount_sen",
	"account_id",
	"to_account_id",
	"category_id",
	"fee_sen",
	"refund_of",
	"note",
] as const;
export const same = (a: Draft, b: Draft) => FIELDS.every((f) => a[f] === b[f]);

/** What an entry does to each account. */
export function moves(e: Draft): [number, number][] {
	switch (e.kind) {
		case "expense":
			return [[e.account_id, -e.amount_sen]];
		case "transfer":
			return [
				[e.account_id, -e.amount_sen],
				[e.to_account_id as number, e.amount_sen - e.fee_sen],
			];
		default:
			return [[e.account_id, e.amount_sen]];
	}
}

const kept = new WeakMap<
	Book,
	{ revision: number; entries: Map<string, EntryRow> }
>();

/** Every entry that counts, by its ID. */
export function entries(book: Book): Map<string, EntryRow> {
	const old = kept.get(book);
	if (old?.revision === book.revision) return old.entries;
	const found = new Map<string, EntryRow>();
	for (const [item, past] of book.all("entry")) {
		const top = book.top("entry", item);
		if (!top.deleted)
			found.set(item, {
				...book.inward(top.data),
				entry_id: item,
				version: past.length,
				deleted: 0,
				recorded_at: top.recorded_at,
			} as unknown as EntryRow);
	}
	kept.set(book, { revision: book.revision, entries: found });
	return found;
}

const refundsOf = (book: Book, id: string) =>
	[...entries(book).values()].filter((e) => e.refund_of === id);
const total = (rows: { amount_sen: number }[]) =>
	rows.reduce((sum, r) => sum + r.amount_sen, 0);

export function balances(book: Book): Map<number, number> {
	const sums = new Map<number, number>();
	for (const e of entries(book).values())
		for (const [account, sen] of moves(e))
			sums.set(account, (sums.get(account) ?? 0) + sen);
	return sums;
}

export function find(book: Book, table: "account" | "category", id: unknown) {
	const uid = book.uid(table, id);
	if (!uid) return null;
	const { data } = book.top(table, uid);
	return { uid, id: id as number, data, archived: Boolean(data.archived) };
}

type Keep = Pick<Draft, "account_id" | "to_account_id" | "category_id"> | null;

function checkAccount(book: Book, id: unknown, old: Keep) {
	const row = find(book, "account", id);
	if (!row) throw new Refused("Choose an account.");
	if (row.archived && id !== old?.account_id && id !== old?.to_account_id)
		throw new Refused("That account is closed. Choose another one.");
	return row;
}

function checkCategory(book: Book, id: unknown, kind: string, old: Keep) {
	const row = find(book, "category", id);
	if (row?.data.kind !== kind) throw new Refused("Choose a category.");
	if (row.archived && id !== old?.category_id)
		throw new Refused("That category is hidden. Choose another one.");
}

export function validate(
	book: Book,
	draft: Draft,
	old: Keep,
	today: string,
): Draft {
	const { kind, amount_sen: amount } = draft;
	const signed = kind === "opening" || kind === "adjustment";
	if (!Number.isSafeInteger(amount) || !Number.isSafeInteger(draft.fee_sen))
		throw new Refused("Amounts must be whole sen.");
	if (!signed && amount <= 0) throw new Refused("Enter an amount above zero.");
	if (Math.abs(amount) > MAX_SEN)
		throw new Refused("That amount is too large.");
	const date = real(draft.date);
	if (date > today) throw new Refused("Choose today or an earlier date.");
	if (date < "1950") throw new Refused("Enter a date from 1950 onwards.");
	const e: Draft = { ...draft, date, note: draft.note.trim() };
	const account = checkAccount(book, e.account_id, old);
	if (kind !== "transfer")
		Object.assign(e, { to_account_id: null, fee_sen: 0 });
	if (kind !== "refund") e.refund_of = null;
	if (
		["income", "expense", "refund"].includes(kind) &&
		account.data.type === "loan"
	)
		throw new Refused("Use a transfer for money going to or from a loan.");

	if (kind === "income" || kind === "expense")
		checkCategory(book, e.category_id, kind, old);
	else if (kind === "transfer") {
		checkAccount(book, e.to_account_id, old);
		if (e.account_id === e.to_account_id)
			throw new Refused("Choose two different accounts.");
		if (e.fee_sen < 0 || e.fee_sen > amount)
			throw new Refused(
				"Fees or interest cannot be more than the amount paid.",
			);
		if (e.fee_sen) checkCategory(book, e.category_id, "expense", old);
		else e.category_id = null;
	} else if (kind === "refund") {
		const original = entries(book).get(e.refund_of ?? "");
		if (original?.kind !== "expense")
			throw new Refused("A refund must belong to an expense.");
		if (e.date < original.date)
			throw new Refused("A refund cannot be dated before the purchase.");
		const others = refundsOf(book, original.entry_id).filter(
			(r) => r.entry_id !== e.entry_id,
		);
		if (total(others) + amount > original.amount_sen)
			throw new Refused("Refunds cannot add up to more than the purchase.");
		e.category_id = original.category_id;
	} else e.category_id = null;
	checkStart(book, e);
	return e;
}

/** An opening balance already contains everything before it, so earlier entries would count twice. */
function checkStart(book: Book, e: Draft) {
	const rows = [...entries(book).values()];
	if (e.kind === "opening") {
		if (
			rows.some(
				(r) =>
					(r.account_id === e.account_id || r.to_account_id === e.account_id) &&
					r.entry_id !== e.entry_id &&
					r.date < e.date,
			)
		)
			throw new Refused(
				"This account has entries before that date. Choose an earlier starting date.",
			);
	} else if (
		rows.some(
			(r) =>
				r.kind === "opening" &&
				(r.account_id === e.account_id || r.account_id === e.to_account_id) &&
				r.date > e.date,
		)
	)
		throw new Refused(
			"That date is before the account's starting date. Its opening balance already includes it. " +
				"Choose a later date, or change the opening balance first.",
		);
}

const record = (book: Book, e: Draft, deleted = false) =>
	book.write("entry", e.entry_id, e as unknown as Data, deleted);

export function add(
	book: Book,
	data: Partial<Draft>,
	today: string,
	id: string = crypto.randomUUID(),
): string {
	// An ID that is already known means the same form was sent twice.
	if (!book.has("entry", id))
		record(
			book,
			validate(book, { ...BLANK, ...data, entry_id: id } as Draft, null, today),
		);
	return id;
}

function current(book: Book, id: string, version: number): EntryRow {
	const old = entries(book).get(id);
	if (!old) throw new Refused("That entry no longer exists.", 404);
	if (old.version !== version)
		throw new Refused(
			"That entry was changed in another window. Reload and try again.",
			409,
		);
	return old;
}

export function edit(
	book: Book,
	id: string,
	version: number,
	data: Partial<Draft>,
	today: string,
) {
	const old = current(book, id, version);
	const draft = { ...old, ...data, entry_id: id };
	if (old.kind === "adjustment")
		throw new Refused("Delete this adjustment and set the balance again.");
	if (
		draft.kind !== old.kind &&
		(draft.kind === "refund" || old.kind === "refund")
	)
		throw new Refused("A refund cannot be turned into another kind of entry.");
	if ((draft.kind === "opening") !== (old.kind === "opening"))
		throw new Refused(
			"An opening balance cannot be turned into another kind of entry.",
		);
	if (old.kind === "opening" && draft.account_id !== old.account_id)
		throw new Refused("An opening balance belongs to its account.");
	const entry = validate(book, draft, old, today);
	if (same(entry, old)) return;
	const refunds = refundsOf(book, id);
	if (refunds.length) {
		if (entry.kind !== "expense")
			throw new Refused(
				"Delete the refunds first. They belong to this expense.",
			);
		if (entry.amount_sen < total(refunds))
			throw new Refused("The amount cannot be less than what was refunded.");
		if (refunds.some((r) => entry.date > r.date))
			throw new Refused("The purchase cannot be dated after its refund.");
	}
	record(book, entry);
	if (entry.category_id !== old.category_id)
		for (const refund of refunds) // a refund always follows its purchase's category
			record(book, { ...refund, category_id: entry.category_id });
}

export function remove(book: Book, id: string, version: number) {
	const old = current(book, id, version);
	if (old.kind === "opening")
		throw new Refused("Change the opening balance instead of deleting it.");
	if (refundsOf(book, id).length)
		throw new Refused("Delete the refunds first. They belong to this expense.");
	record(book, old, true);
}

export function setBalance(
	book: Book,
	account: number,
	actual: number,
	today: string,
) {
	const difference = actual - (balances(book).get(account) ?? 0);
	if (difference)
		add(
			book,
			{
				kind: "adjustment",
				date: today,
				amount_sen: difference,
				account_id: account,
			},
			today,
		);
}

// Accounts, categories and budgets

function refuseUsed(
	book: Book,
	table: "account" | "category",
	name: string,
	uid: string,
	kind: unknown,
) {
	for (const [item] of book.all(table))
		if (
			item !== uid &&
			plainName(book.name(table, item)) === plainName(name) &&
			(table === "account" || book.top(table, item).data.kind === kind)
		)
			throw new Refused("That name is already used.");
}

export function addAccount(
	book: Book,
	name: string,
	type: string,
	sen: number,
	date: string,
	today: string,
) {
	refuseUsed(book, "account", name, "", "");
	const uid = crypto.randomUUID();
	book.write("account", uid, { name, type, archived: 0 });
	const id = book.number("account", uid);
	add(book, { kind: "opening", date, amount_sen: sen, account_id: id }, today);
	return id;
}

export function addCategory(book: Book, name: string, kind: string) {
	refuseUsed(book, "category", name, "", kind);
	book.write("category", crypto.randomUUID(), { name, kind, archived: 0 });
}

export function change(
	book: Book,
	table: "account" | "category",
	id: number,
	name: string,
	archived: boolean,
) {
	const old = find(book, table, id);
	if (!old) throw new Refused("That item no longer exists.", 404);
	if (book.name(table, old.uid) === name && old.archived === archived) return;
	if (table === "account" && archived && balances(book).get(id))
		throw new Refused("Bring the balance to zero before closing this account.");
	refuseUsed(book, table, name, old.uid, old.data.kind);
	book.write(table, old.uid, { ...old.data, name, archived: Number(archived) });
}

export function setLimit(
	book: Book,
	id: number,
	month: string,
	sen: number | null,
) {
	const row = find(book, "category", id);
	if (row?.data.kind !== "expense")
		throw new Refused("Budgets are for expense categories.");
	book.write("budget", `${row.uid}|${month}`, { limit_sen: sen });
}
