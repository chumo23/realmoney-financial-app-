import { useCallback, useEffect, useState } from "react";

export type AccountType =
	| "cash"
	| "bank"
	| "ewallet"
	| "card"
	| "loan"
	| "savings";
export type Kind =
	| "income"
	| "expense"
	| "transfer"
	| "refund"
	| "opening"
	| "adjustment";

export interface Entry {
	entry_id: string;
	version: number;
	deleted: number;
	kind: Kind;
	date: string;
	amount_sen: number;
	account_id: number;
	to_account_id: number | null;
	category_id: number | null;
	fee_sen: number;
	refund_of: string | null;
	note: string;
	recorded_at: string;
	original_note?: string | null;
}
export interface Account {
	id: number;
	name: string;
	type: AccountType;
	archived: number;
	balance_sen: number;
	opening: Entry;
}
export interface Category {
	id: number;
	name: string;
	kind: "income" | "expense";
	archived: number;
}
export interface Setup {
	today: string;
	accounts: Account[];
	categories: Category[];
}
export interface EntryList {
	count: number;
	income_sen: number;
	spent_sen: number;
	entries: Entry[];
}
export interface BudgetRow {
	id: number;
	name: string;
	limit_sen: number | null;
	spent_sen: number;
}
export interface Line {
	name: string;
	sen: number;
}
export interface StatementData {
	month: string;
	income: Line[];
	spending: Line[];
	income_sen: number;
	spent_sen: number;
	net_sen: number;
	accounts: { id: number; name: string; start_sen: number; end_sen: number }[];
	change_sen: number;
	opening_sen: number;
	adjustment_sen: number;
	refund_timing_sen: number;
}
export interface Trends {
	first: string;
	balances: Record<string, number[]>;
	spent: Record<string, number>;
}
export interface Plan {
	plan_id: string;
	version: number;
	name: string;
	kind: "income" | "expense" | "transfer";
	amount_sen: number;
	account_id: number;
	to_account_id: number | null;
	category_id: number | null;
	fee_sen: number;
	unit: "once" | "week" | "month" | "year";
	step: number;
	first: string;
	last: string | null;
	/** The earliest due date not dealt with yet. */
	next: string | null;
}
export interface Due {
	plan_id: string;
	due: string;
}
export interface Goal {
	goal_id: string;
	version: number;
	name: string;
	target_sen: number;
	account_id: number;
	by_date: string | null;
	finished_on: string | null;
	saved_sen: number;
	monthly_sen: number | null;
}
export interface PlansData {
	plans: Plan[];
	due: Due[];
	skipped: Due[];
	goals: Goal[];
}
export interface MonthRow {
	month: string;
	income_sen: number;
	spent_sen: number;
}

/** Something only the person can settle after two devices were changed apart. */
export interface Version {
	id: string;
	deleted: number;
	recorded_at: string;
	device: string;
	data: Record<string, string | number | null>;
}
export type Check = { key: string } & (
	| { type: "edited"; kind: string; item: string; versions: Version[] }
	| {
			type: "twice" | "balance" | "refund" | "early" | "paid" | "skipped";
			entries: Entry[];
			due?: string;
	  }
	| { type: "closed"; account_id: number }
	| { type: "name"; kind: "account" | "category"; id: number }
);

export const TYPES: Record<AccountType, string> = {
	bank: "Bank",
	ewallet: "E-wallet",
	cash: "Cash",
	card: "Credit card",
	loan: "Loan",
	savings: "Savings or investments",
};
export const owes = (type: AccountType) => type === "card" || type === "loan";

/** On the phone, the app answers its own screens instead of asking the PC. */
type Answer = (
	method: string,
	path: string,
	body?: unknown,
) => Promise<unknown>;
let here: Answer | null = null;
export function answerHere(answer: Answer) {
	here = answer;
}

const TOKEN = "session-token";
const given = /^#token=(.+)$/.exec(location.hash);
if (given) {
	sessionStorage.setItem(TOKEN, given[1]);
	history.replaceState(null, "", "#home");
}

export async function send(
	method: string,
	path: string,
	body?: unknown,
): Promise<Response> {
	if (here) return new Response(JSON.stringify(await here(method, path, body)));
	const raw = body instanceof Blob;
	let response: Response;
	try {
		response = await fetch(`/api/${path}`, {
			method,
			headers: {
				"X-Session-Token": sessionStorage.getItem(TOKEN) ?? "",
				...(raw || body === undefined
					? {}
					: { "Content-Type": "application/json" }),
			},
			body: raw ? body : body === undefined ? undefined : JSON.stringify(body),
		});
	} catch {
		throw new Error("The app has stopped. Open it again from its shortcut.");
	}
	if (!response.ok) {
		const problem = await response.json().catch(() => null);
		throw new Error(problem?.error ?? "Something went wrong.");
	}
	return response;
}

/** Load data and load it again whenever the path or `stamp` changes. */
export function useLoad<T>(
	path: string,
	stamp: number,
): { data: T | null; error: string } {
	const [state, setState] = useState<{ data: T | null; error: string }>({
		data: null,
		error: "",
	});
	// biome-ignore lint/correctness/useExhaustiveDependencies: a new stamp asks for a reload
	useEffect(() => {
		let live = true;
		send("GET", path)
			.then((r) => r.json())
			.then((data) => live && setState({ data, error: "" }))
			.catch(
				(e: Error) =>
					live && setState((old) => ({ data: old.data, error: e.message })),
			);
		return () => {
			live = false;
		};
	}, [path, stamp]);
	return state;
}

/** Run one save at a time and hold its error message. */
export function useSave() {
	const [busy, setBusy] = useState(false);
	const [error, setError] = useState("");
	const run = useCallback(async (work: () => Promise<void>) => {
		setBusy(true);
		setError("");
		try {
			await work();
		} catch (e) {
			setError((e as Error).message);
		}
		setBusy(false);
	}, []);
	return { busy, error, setError, run };
}
