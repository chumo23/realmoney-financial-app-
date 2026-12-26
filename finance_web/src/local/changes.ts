/**
 * The list of changes, and everything the phone knows worked out from it.
 * The rules match finance/changes.py and finance/records.py on the PC. cases.json holds both to the same answers.
 */

export type Kind =
	| "device"
	| "account"
	| "category"
	| "budget"
	| "entry"
	| "plan"
	| "skip"
	| "goal"
	| "check";
export type Value = string | number | null;
export type Data = Record<string, Value>;
export interface Change {
	device: string;
	seq: number;
	kind: Kind;
	item: string;
	deleted: number;
	recorded_at: string;
	seen: Record<string, number>;
	data: Data;
}

export const KINDS: Kind[] = [
	"device",
	"account",
	"category",
	"budget",
	"entry",
	"plan",
	"skip",
	"goal",
	"check",
];
const MOVE = [
	"kind",
	"amount_sen",
	"account_id",
	"to_account_id",
	"category_id",
	"fee_sen",
];
export const FIELDS: Record<Kind, string[]> = {
	device: ["name"],
	account: ["name", "type", "archived"],
	category: ["name", "kind", "archived"],
	budget: ["limit_sen"],
	entry: [...MOVE, "date", "refund_of", "note"],
	plan: ["name", ...MOVE, "unit", "step", "first", "last"],
	skip: [],
	goal: ["name", "target_sen", "account_id", "by_date", "finished_on"],
	check: [],
};
const POINTS_AT = {
	account_id: "account",
	to_account_id: "account",
	category_id: "category",
} as const;

/** A refusal with a message for the person. */
export class Refused extends Error {
	constructor(
		message: string,
		readonly status = 400,
	) {
		super(message);
	}
}

export const idOf = (c: Change) => `${c.device}:${c.seq}`;

/** Order by several keys in turn. Text goes by character code, as on the PC. */
export function by<T>(...keys: ((x: T) => string | number | boolean)[]) {
	return (a: T, b: T) => {
		for (const key of keys) {
			const x = key(a);
			const y = key(b);
			if (x < y) return -1;
			if (x > y) return 1;
		}
		return 0;
	};
}

/** Whether a change was made with the other one already in the list. */
export const knew = (a: Change, b: Change) =>
	a.device === b.device ? a.seq > b.seq : (a.seen[b.device] ?? 0) >= b.seq;

/** The versions nobody has replaced, the one that counts first. More than one means edits crossed. */
export function newest(changes: Change[]): Change[] {
	return changes
		.filter((c) => !changes.some((o) => o !== c && knew(o, c)))
		.sort(
			by<Change>(
				(c) => !c.deleted,
				(c) => c.recorded_at,
				(c) => c.device,
				(c) => c.seq,
			),
		)
		.reverse();
}

/** The PC compares names this way: only A to Z ignore case. */
export const plainName = (name: string) =>
	name.replace(/[A-Z]/g, (c) => c.toLowerCase());

let latest = 0;
/** The same form as on the PC, so that times can be compared as text. No two are equal. */
export function now(): string {
	latest = Math.max(Date.now() * 1000, latest + 1); // millionths of a second
	const [date] = new Date(latest / 1000).toISOString().split(".");
	return `${date}.${String(latest % 1_000_000).padStart(6, "0")}+00:00`;
}

/** Where the list is kept. Nothing counts as saved until `append` has finished. */
export interface Disk {
	append(changes: Change[]): Promise<void>;
}

export class Book {
	readonly changes: Change[] = [];
	private items = new Map<string, Change[]>();
	private ends = new Map<string, Change[]>();
	private last: Record<string, number> = {};
	/** Accounts and categories have numbers on the screens. They last as long as the app is open. */
	private numbers = {
		account: new Map<string, number>(),
		category: new Map<string, number>(),
	};
	private shown = {
		account: new Map<string, string>(),
		category: new Map<string, string>(),
	};
	/** Goes up with every change, so that worked-out answers can be kept until then. */
	revision = 0;

	constructor(
		readonly device: string,
		changes: Change[],
		private disk: Disk,
		readonly clock: () => string = now,
	) {
		this.take(changes);
	}

	private take(changes: Change[]) {
		const order = by<Change>(
			(c) => KINDS.indexOf(c.kind),
			(c) => c.recorded_at,
			(c) => c.device,
			(c) => c.seq,
		);
		for (const c of [...changes].sort(order)) {
			const key = `${c.kind} ${c.item}`;
			this.changes.push(c);
			this.items.set(key, [...(this.items.get(key) ?? []), c]);
			this.ends.delete(key);
			this.last[c.device] = Math.max(this.last[c.device] ?? 0, c.seq);
			if (c.kind === "account" || c.kind === "category") {
				const numbers = this.numbers[c.kind];
				if (!numbers.has(c.item)) numbers.set(c.item, numbers.size + 1);
			}
		}
		this.settleNames("account");
		this.settleNames("category");
		this.revision++;
	}

	/** Go back to how things were before a refused or unsaved change. */
	private forget(count: number) {
		const kept = this.changes.slice(0, count);
		this.changes.length = 0;
		this.items.clear();
		this.ends.clear();
		this.last = {};
		this.take(kept);
		for (const table of ["account", "category"] as const)
			for (const uid of this.numbers[table].keys())
				if (!this.has(table, uid)) this.numbers[table].delete(uid);
	}

	/** Two devices can use one name for two items, so the later gets a number. */
	private settleNames(table: "account" | "category") {
		const items = this.all(table).map(([item, past]) => {
			const { name, kind } = this.top(table, item).data;
			const first = past.map((c) => c.recorded_at).sort()[0];
			return {
				item,
				name: String(name),
				kind: table === "category" ? kind : "",
				first,
			};
		});
		const key = (kind: Value, name: string) => `${kind} ${plainName(name)}`;
		const wanted = new Set(items.map((i) => key(i.kind, i.name)));
		const used = new Set<string>();
		const result = new Map<string, string>();
		items.sort(
			by(
				(i) => i.first,
				(i) => i.item,
			),
		);
		for (const { item, name, kind } of items) {
			let shown = name;
			for (
				let n = 2;
				used.has(key(kind, shown)) ||
				(shown !== name && wanted.has(key(kind, shown)));
				n++
			)
				shown = `${name} (${n})`;
			used.add(key(kind, shown));
			result.set(item, shown);
		}
		this.shown[table] = result;
	}

	/** Every item of one kind with its changes. */
	all(kind: Kind): [string, Change[]][] {
		const start = `${kind} `;
		return [...this.items]
			.filter(([key]) => key.startsWith(start))
			.map(([key, past]) => [key.slice(start.length), past]);
	}
	past(kind: Kind, item: string): Change[] {
		return this.items.get(`${kind} ${item}`) ?? [];
	}
	has(kind: Kind, item: string): boolean {
		return this.items.has(`${kind} ${item}`);
	}
	newest(kind: Kind, item: string): Change[] {
		const key = `${kind} ${item}`;
		let ends = this.ends.get(key);
		if (!ends) {
			ends = newest(this.past(kind, item));
			this.ends.set(key, ends);
		}
		return ends;
	}
	/** The version that counts. */
	top(kind: Kind, item: string): Change {
		return this.newest(kind, item)[0];
	}

	name(table: "account" | "category", uid: string): string {
		return this.shown[table].get(uid) ?? "";
	}
	number(table: "account" | "category", uid: string): number {
		const found = this.numbers[table].get(uid);
		if (!found) throw new Error("a change points at something missing");
		return found;
	}
	uid(table: "account" | "category", id: unknown): string | undefined {
		return [...this.numbers[table]].find(
			([uid, n]) => n === id && this.has(table, uid),
		)?.[0];
	}
	/** Text IDs to the numbers used on the screens, and back. */
	inward(data: Data): Data {
		const row = { ...data };
		for (const [field, table] of Object.entries(POINTS_AT))
			if (row[field] != null)
				row[field] = this.number(table, String(row[field]));
		return row;
	}
	outward(row: Data): Data {
		const data = { ...row };
		for (const [field, table] of Object.entries(POINTS_AT))
			if (data[field] != null)
				data[field] = this.uid(table, data[field]) ?? null;
		return data;
	}

	seen(): Record<string, number> {
		return { ...this.last };
	}

	/** Note a change made on this phone. Only inside `change`. */
	write(kind: Kind, item: string, row: Data, deleted = false) {
		const { [this.device]: mine = 0, ...seen } = this.last;
		const data = this.outward(row);
		this.take([
			{
				device: this.device,
				seq: mine + 1,
				kind,
				item,
				deleted: Number(deleted),
				recorded_at: this.clock(),
				seen,
				data: Object.fromEntries(FIELDS[kind].map((f) => [f, data[f] ?? null])),
			},
		]);
	}

	private queue: Promise<unknown> = Promise.resolve();

	/** One all-or-nothing change, finished only once it is on the disk. */
	change<T>(work: () => T): Promise<T> {
		const turn = this.queue.then(async () => {
			const before = this.changes.length;
			try {
				const result = work();
				const added = this.changes.slice(before);
				if (added.length) await this.disk.append(added);
				return result;
			} catch (e) {
				if (this.changes.length > before) this.forget(before);
				throw e;
			}
		});
		this.queue = turn.catch(() => undefined);
		return turn;
	}

	/** What this phone has that the other device has not seen. */
	missing(theirs: Record<string, number>): Change[] {
		return this.changes
			.filter((c) => c.seq > (theirs[c.device] ?? 0))
			.sort(
				by(
					(c) => c.device,
					(c) => c.seq,
				),
			);
	}

	/** Add another device's changes. */
	bringIn(incoming: Change[]): Promise<number> {
		return this.change(() => {
			const known = this.seen();
			const added: Change[] = [];
			for (const c of [...incoming].sort(
				by(
					(x) => x.device,
					(x) => x.seq,
				),
			)) {
				if (c.seq <= (known[c.device] ?? 0)) continue;
				if (
					c.seq !== (known[c.device] ?? 0) + 1 ||
					c.device === this.device ||
					!KINDS.includes(c.kind)
				)
					throw new Error("some changes are missing");
				known[c.device] = c.seq;
				added.push(c);
			}
			for (const c of added)
				for (const [device, seq] of Object.entries(c.seen))
					if (seq > (known[device] ?? 0))
						throw new Error("some changes are missing");
			if (added.length) this.take(added);
			return added.length;
		});
	}
}
