/** Things only the person can settle after a sync. The same as the second half of finance/merge.py on the PC. */
import { type Book, by, type Change, idOf, knew, Refused } from "./changes";
import { shift, today } from "./days";
import { balances, type EntryRow, entries } from "./ledger";
import { paid, until } from "./plans";
import { table } from "./reports";

const crossed = (a: Change, b: Change) => !knew(a, b) && !knew(b, a);

function groups<T>(rows: T[], key: (row: T) => string): Map<string, T[]> {
	const found = new Map<string, T[]>();
	for (const row of rows)
		found.set(key(row), [...(found.get(key(row)) ?? []), row]);
	return found;
}

type Question = { key: string; type: string } & Record<string, unknown>;

export function toCheck(book: Book): Question[] {
	return [...questions(book)].filter((q) => !book.has("check", q.key));
}

function* questions(book: Book): Generator<Question> {
	const device = (id: string) =>
		book.has("device", id) ? String(book.top("device", id).data.name) : "";
	const show = (c: Change) => ({
		id: idOf(c),
		deleted: c.deleted,
		recorded_at: c.recorded_at,
		device: device(c.device),
		data: book.inward(c.data),
	});
	for (const kind of [
		"account",
		"category",
		"budget",
		"entry",
		"plan",
		"skip",
		"goal",
	] as const)
		for (const [item] of book.all(kind)) {
			const ends = book.newest(kind, item);
			const differ = new Set(
				ends.map((c) =>
					c.deleted ? "" : JSON.stringify(Object.entries(c.data).sort()),
				),
			);
			if (differ.size > 1)
				yield {
					type: "edited",
					key: `edited|${kind}|${item}`,
					kind,
					item,
					versions: ends.map(show),
				};
		}

	const all = entries(book);
	const rows = [...all.values()];
	const ask = (type: string, ids: string[], more = {}): Question => ({
		type,
		key: [type, ...ids].join("|"),
		entries: ids.map((id) => all.get(id)).filter(Boolean),
		...more,
	});
	const top = (e: EntryRow) => book.top("entry", e.entry_id);
	const first = (e: EntryRow) =>
		[...book.past("entry", e.entry_id)].sort(by((c) => c.recorded_at, idOf))[0];

	// The same purchase typed on both devices
	const typed = rows.filter((e) =>
		["income", "expense", "transfer"].includes(e.kind),
	);
	const alike = groups(typed, (e) =>
		[e.kind, e.date, e.amount_sen, e.account_id, e.to_account_id].join("|"),
	);
	for (const group of alike.values()) {
		const sorted = group.sort(by((e) => e.entry_id));
		for (const [i, a] of sorted.entries())
			for (const b of sorted.slice(i + 1))
				if (first(a).device !== first(b).device && crossed(first(a), first(b)))
					yield ask("twice", [a.entry_id, b.entry_id]);
	}

	// A corrected balance that could not include the other device's entries
	const corrections = rows.filter((e) => e.kind === "adjustment");
	for (const e of corrections) {
		const late = rows.filter(
			(o) =>
				o !== e &&
				crossed(top(e), top(o)) &&
				o.date <= e.date &&
				(o.account_id === e.account_id || o.to_account_id === e.account_id) &&
				o.kind !== "opening",
		);
		const again = corrections.some(
			(o) =>
				o.account_id === e.account_id &&
				knew(top(o), top(e)) &&
				late.every((x) => knew(top(o), top(x))),
		);
		if (late.length && !again) yield ask("balance", [e.entry_id]);
	}

	// Refunds that no longer fit their purchase
	const refunds = groups(
		rows.filter((e) => e.refund_of),
		(e) => String(e.refund_of),
	);
	for (const [bought, found] of refunds) {
		const e = all.get(bought);
		if (
			e?.kind !== "expense" ||
			found.reduce((n, r) => n + r.amount_sen, 0) > e.amount_sen ||
			found.some((r) => r.date < e.date)
		)
			yield ask("refund", [bought, ...found.map((r) => r.entry_id).sort()]);
	}

	// Entries dated before their account's opening balance
	const opened = new Map(
		rows.filter((e) => e.kind === "opening").map((e) => [e.account_id, e.date]),
	);
	for (const e of [...rows].sort(by((r) => r.entry_id)))
		if (
			[e.account_id, e.to_account_id].some(
				(a) => e.date < (opened.get(a as number) ?? ""),
			)
		)
			yield ask("early", [e.entry_id]);

	const sums = balances(book);
	for (const a of table(book, "account"))
		if (a.archived && sums.get(a.id))
			yield {
				type: "closed",
				key: `closed|${book.uid("account", a.id)}`,
				account_id: a.id,
			};

	for (const kind of ["account", "category"] as const)
		for (const row of table(book, kind)) {
			const uid = String(book.uid(kind, row.id));
			if (row.name !== book.top(kind, uid).data.name)
				yield { type: "name", key: `name|${kind}|${uid}`, kind, id: row.id };
		}

	// One due date paid twice, or both paid and skipped
	const horizon = shift(today(), 400);
	for (const [plan, past] of book.all("plan")) {
		const dues = new Set(
			past.flatMap((c) => [...until(c.data as never, horizon)]),
		);
		for (const due of [...dues].sort()) {
			const ids = paid(book, plan, due);
			const item = `${plan}|${due}`;
			if (ids.length > 1) yield ask("paid", ids, { plan_id: plan, due });
			else if (
				ids.length &&
				book.has("skip", item) &&
				!book.top("skip", item).deleted
			)
				yield ask("skipped", ids, { plan_id: plan, due });
		}
	}
}

/** Keep one version of an item edited on both devices, or note that something else is fine as it is. */
export function answer(book: Book, key: string, keep: string | null) {
	const question = toCheck(book).find((q) => q.key === key);
	if (!question)
		throw new Refused("That was already settled. Reload to see it.", 409);
	if (question.type !== "edited") return book.write("check", key, {});
	const { kind, item } = question as unknown as { kind: "entry"; item: string };
	const chosen = book.newest(kind, item).find((c) => idOf(c) === keep);
	if (!chosen) throw new Refused("Choose which one to keep.");
	book.write(kind, item, book.inward(chosen.data), Boolean(chosen.deleted));
}

/** Equal on two devices only when the same versions count and every balance agrees. */
export async function fingerprint(book: Book): Promise<string> {
	const lines: string[] = [];
	for (const key of new Set(book.changes.map((c) => `${c.kind} ${c.item}`))) {
		const at = key.indexOf(" ");
		lines.push(
			`${key} ${idOf(book.top(key.slice(0, at) as "entry", key.slice(at + 1)))}`,
		);
	}
	for (const [id, sen] of balances(book))
		lines.push(`balance ${book.uid("account", id)} ${sen}`);
	const bytes = new TextEncoder().encode(lines.sort(by((l) => l)).join("\n"));
	const hash = await crypto.subtle.digest("SHA-256", bytes);
	return [...new Uint8Array(hash)]
		.map((b) => b.toString(16).padStart(2, "0"))
		.join("");
}
