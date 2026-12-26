/** Planned payments and savings goals. The same as finance/plans.py on the PC. */
import { type Book, by, type Data, plainName, Refused } from "./changes";
import { day, daysIn, real, shift } from "./days";
import {
	add,
	balances,
	type Draft,
	BLANK,
	entries,
	find,
	same,
	validate,
} from "./ledger";
import { uuid5 } from "./uuid5";

const AHEAD = 60; // days ahead that payments are listed

interface Schedule {
	first: string;
	last: string | null;
	unit: string;
	step: number;
}
export type PlanRow = Schedule &
	Pick<
		Draft,
		| "kind"
		| "amount_sen"
		| "account_id"
		| "to_account_id"
		| "category_id"
		| "fee_sen"
	> & {
		plan_id: string;
		version: number;
		name: string;
	};

function checked(text: unknown): string {
	const date = real(text);
	if (date < "1950" || date > "2200-12-31")
		throw new Refused("Enter a valid date.");
	return date;
}

/** Every due date in order. A plan for the 31st falls on the last day of shorter months. */
export function* dueDates(plan: Schedule): Generator<string> {
	const [y, m, d] = plan.first.split("-").map(Number);
	const last = plan.last ?? "2200-12-31";
	for (let n = 0; ; n++) {
		let when: string;
		if (plan.unit === "week") when = shift(plan.first, 7 * plan.step * n);
		else {
			const months = m - 1 + plan.step * n * (plan.unit === "year" ? 12 : 1);
			const year = y + Math.floor(months / 12);
			const month = (months % 12) + 1;
			when = day(year, month, Math.min(d, daysIn(year, month)));
		}
		if (when > last) return;
		yield when;
		if (plan.unit === "once") return;
	}
}

export function* until(plan: Schedule, end: string): Generator<string> {
	for (const when of dueDates(plan)) {
		if (when > end) return;
		yield when;
	}
}

/** The entry for one due date has a fixed ID, so recording it on two devices gives one entry. */
export function* entryIds(plan: string, due: string): Generator<string> {
	for (let n = 0; ; n++) yield uuid5(plan, n ? `${due}/${n}` : due);
}

const live = (book: Book, kind: "plan" | "goal" | "skip", item: string) =>
	book.has(kind, item) && !book.top(kind, item).deleted;

/** The entries that count for one due date. */
export function paid(book: Book, plan: string, due: string): string[] {
	const found: string[] = [];
	for (const id of entryIds(plan, due)) {
		if (!book.has("entry", id)) return found;
		if (entries(book).has(id)) found.push(id);
	}
	return found;
}

const skipped = (book: Book, plan: string, due: string) =>
	live(book, "skip", `${plan}|${due}`);

function next(book: Book, plan: PlanRow): string | null {
	for (const due of dueDates(plan))
		if (
			!skipped(book, plan.plan_id, due) &&
			!paid(book, plan.plan_id, due).length
		)
			return due;
	return null;
}

function rowOf<T>(book: Book, kind: "plan" | "goal", item: string): T {
	return {
		...book.inward(book.top(kind, item).data),
		[`${kind}_id`]: item,
		version: book.past(kind, item).length,
	} as T;
}

function current<T>(
	book: Book,
	kind: "plan" | "goal",
	item: string,
	version?: number,
): T {
	if (!live(book, kind, item))
		throw new Refused("That item no longer exists.", 404);
	if (version !== undefined && book.past(kind, item).length !== version)
		throw new Refused(
			"That was changed in another window. Reload and try again.",
			409,
		);
	return rowOf<T>(book, kind, item);
}

export type PlanDraft = Omit<PlanRow, "plan_id" | "version" | "first"> & {
	next: string;
};

export function savePlan(
	book: Book,
	id: string,
	version: number,
	data: PlanDraft,
	today: string,
) {
	const old = version ? current<PlanRow>(book, "plan", id, version) : null;
	if (!old && book.has("plan", id)) return; // the same form was sent twice
	const first = checked(data.next);
	const last = data.last && data.unit !== "once" ? checked(data.last) : null;
	if (last && last < first)
		throw new Refused("The end date cannot be before the next due date.");
	const step = data.unit === "once" ? 1 : data.step;
	// The same rules as a real entry, as if it were recorded today.
	const move = validate(
		book,
		{
			entry_id: id,
			kind: data.kind,
			amount_sen: data.amount_sen,
			account_id: data.account_id,
			to_account_id: data.to_account_id,
			category_id: data.category_id,
			fee_sen: data.fee_sen,
			date: today,
			refund_of: null,
			note: "",
		},
		old,
		today,
	);
	const plan = { ...move, name: data.name, unit: data.unit, step, first, last };
	if (
		old &&
		old.unit === plan.unit &&
		old.step === step &&
		next(book, old) === first
	)
		plan.first = old.first; // the schedule did not change, so the 31st stays the 31st
	else if (first < shift(today, -366))
		throw new Refused("Choose a due date within the last year, or later.");
	book.write("plan", id, plan as unknown as Data);
}

function checkDue(book: Book, id: string, due: string): string {
	const when = checked(due);
	const plan = current<PlanRow>(book, "plan", id);
	if (![...until(plan, when)].includes(when))
		throw new Refused(
			"That payment is no longer planned. Reload and try again.",
			409,
		);
	return when;
}

const ALREADY = "That payment was already recorded. Reload to see it.";

export function record(
	book: Book,
	id: string,
	dueDate: string,
	data: Partial<Draft>,
	today: string,
) {
	const due = checkDue(book, id, dueDate);
	if (skipped(book, id, due))
		throw new Refused("That payment was skipped. Bring it back first.", 409);
	for (const entryId of entryIds(id, due)) {
		const entry = entries(book).get(entryId);
		if (entry) {
			const sent = validate(
				book,
				{ ...BLANK, ...data, entry_id: entryId } as Draft,
				entry,
				today,
			);
			if (same(sent, entry)) return; // the same form was sent twice
			throw new Refused(ALREADY, 409);
		}
		if (!book.has("entry", entryId)) {
			add(book, data, today, entryId);
			return;
		}
	}
}

export function skip(book: Book, id: string, dueDate: string) {
	const due = checkDue(book, id, dueDate);
	if (paid(book, id, due).length) throw new Refused(ALREADY, 409);
	if (!skipped(book, id, due)) book.write("skip", `${id}|${due}`, {});
}

export function unskip(book: Book, id: string, due: string) {
	if (skipped(book, id, due)) book.write("skip", `${id}|${due}`, {}, true);
}

/** Entries already recorded from a plan stay. */
export function remove(
	book: Book,
	kind: "plan" | "goal",
	id: string,
	version: number,
) {
	book.write(kind, id, current<Data>(book, kind, id, version), true);
}

export interface GoalRow {
	goal_id: string;
	version: number;
	name: string;
	target_sen: number;
	account_id: number;
	by_date: string | null;
	finished_on: string | null;
}
export type GoalDraft = Omit<GoalRow, "goal_id" | "version" | "finished_on"> & {
	finished?: boolean;
};

export function saveGoal(
	book: Book,
	id: string,
	version: number,
	data: GoalDraft,
	today: string,
) {
	const old = version ? current<GoalRow>(book, "goal", id, version) : null;
	if (!old && book.has("goal", id)) return;
	const account = find(book, "account", data.account_id);
	if (!account || account.data.type === "card" || account.data.type === "loan")
		throw new Refused("Choose the account that holds the savings.");
	if (account.archived && old?.account_id !== account.id)
		throw new Refused("That account is closed. Choose another one.");
	const byDate = data.by_date ? checked(data.by_date) : null;
	if (byDate && byDate <= today && old?.by_date !== byDate)
		throw new Refused("Choose a date after today.");
	book.write("goal", id, {
		name: data.name,
		target_sen: data.target_sen,
		account_id: data.account_id,
		by_date: byDate,
		finished_on: data.finished ? (old?.finished_on ?? today) : null,
	});
}

/** Goals that share an account are filled from its balance one after another, the earliest date first. */
export function goals(book: Book, today: string) {
	const left = new Map(
		[...balances(book)].map(([id, sen]) => [id, Math.max(sen, 0)]),
	);
	return book
		.all("goal")
		.filter(([id]) => live(book, "goal", id))
		.map(([id, past]) => ({
			...rowOf<GoalRow>(book, "goal", id),
			saved_sen: 0,
			monthly_sen: null as number | null,
			began: past.map((c) => c.recorded_at).sort()[0],
		}))
		.sort(
			by(
				(g) => g.finished_on !== null,
				(g) => g.by_date === null,
				(g) => g.by_date ?? "",
				(g) => g.began,
				(g) => g.goal_id,
			),
		)
		.map(({ began: _, ...goal }) => {
			if (goal.finished_on !== null) return goal;
			const have = left.get(goal.account_id) ?? 0;
			goal.saved_sen = Math.min(have, goal.target_sen);
			left.set(goal.account_id, have - goal.saved_sen);
			const short = goal.target_sen - goal.saved_sen;
			if (short && goal.by_date && goal.by_date > today) {
				const [y, m] = goal.by_date.split("-").map(Number);
				const [ty, tm] = today.split("-").map(Number);
				goal.monthly_sen = Math.ceil(
					short / Math.max((y - ty) * 12 + m - tm, 1),
				);
			}
			return goal;
		});
}

export function overview(book: Book, today: string) {
	const rows = book
		.all("plan")
		.filter(([id]) => live(book, "plan", id))
		.map(([id]) => rowOf<PlanRow>(book, "plan", id))
		.sort(
			by(
				(p) => plainName(p.name),
				(p) => p.plan_id,
			),
		);
	const due: { plan_id: string; due: string }[] = [];
	const passed: { plan_id: string; due: string }[] = [];
	for (const plan of rows)
		for (const when of until(plan, shift(today, AHEAD))) {
			if (skipped(book, plan.plan_id, when)) {
				if (when >= shift(today, -AHEAD))
					passed.push({ plan_id: plan.plan_id, due: when });
			} else if (!paid(book, plan.plan_id, when).length)
				due.push({ plan_id: plan.plan_id, due: when });
		}
	return {
		plans: rows.map((p) => ({ ...p, next: next(book, p) })),
		due: due.sort(by((d) => d.due)),
		skipped: passed.sort(by((d) => d.due)),
		goals: goals(book, today),
	};
}
