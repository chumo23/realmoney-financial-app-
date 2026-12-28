/** Answers the screens on the phone, in place of the PC's local service (finance/api.py). */
import { type Book, by, Refused } from "./changes";
import { answer, toCheck } from "./checks";
import * as days from "./days";
import * as ledger from "./ledger";
import * as plans from "./plans";
import * as reports from "./reports";

// biome-ignore lint/suspicious/noExplicitAny: the forms send what the PC's service expects
type Body = any;
const FORM = "Check the form. Something is missing or not valid.";

function named(body: Body): Body {
	const name = String(body?.name ?? "").trim();
	if (!name || name.length > 60) throw new Refused(FORM, 422);
	return { ...body, name };
}
function whole(body: Body): Body {
	for (const [field, value] of Object.entries(body ?? {}))
		if (
			field.endsWith("_sen") &&
			value !== null &&
			(!Number.isSafeInteger(value) ||
				Math.abs(value as number) > ledger.MAX_SEN)
		)
			throw new Refused(FORM, 422);
	if (String(body?.note ?? "").length > 300) throw new Refused(FORM, 422);
	return body;
}

export function serve(book: Book, today: () => string = days.today) {
	const read = (path: string, q: URLSearchParams): unknown => {
		const [what, id, more] = path.split("/");
		const number = (key: string) =>
			q.has(key) ? Number(q.get(key)) : undefined;
		switch (what) {
			case "setup": {
				const sums = ledger.balances(book);
				const opened = new Map(
					[...ledger.entries(book).values()]
						.filter((e) => e.kind === "opening")
						.map((e) => [e.account_id, e]),
				);
				return {
					today: today(),
					accounts: reports.table(book, "account").map((a) => ({
						...a,
						balance_sen: sums.get(a.id) ?? 0,
						opening: opened.get(a.id) ?? null,
					})),
					categories: reports.table(book, "category"),
				};
			}
			case "entries":
				if (more === "versions") {
					const top = book.has("entry", id) ? book.top("entry", id) : null;
					return [...book.past("entry", id)]
						.sort(
							by(
								(c) => c === top,
								(c) => c.recorded_at,
								(c) => c.device,
								(c) => c.seq,
							),
						)
						.map((c, n) => ({
							...book.inward(c.data),
							entry_id: id,
							version: n + 1,
							deleted: c.deleted,
							recorded_at: c.recorded_at,
						}))
						.reverse();
				}
				return reports.list(book, {
					start: q.get("start") ?? undefined,
					end: q.get("end") ?? undefined,
					category: number("category"),
					account: number("account"),
					kind: q.get("kind") ?? undefined,
					text: q.get("text") ?? undefined,
					limit: number("limit"),
					offset: number("offset"),
				});
			case "months":
				return reports.months(book, Number(q.get("year")));
			case "statement":
				return reports.statement(book, String(q.get("month")));
			case "trends":
				return reports.trends(book, today());
			case "budgets":
				return reports.budgets(book, String(q.get("month")));
			case "plans":
				return plans.overview(book, today());
			case "checks":
				return toCheck(book);
		}
		throw new Refused("Something went wrong.", 404);
	};

	const write = (
		method: string,
		path: string,
		q: URLSearchParams,
		body: Body,
	): unknown => {
		const [what, id, more] = path.split("/");
		const version = Number(q.get("version") ?? 0);
		const now = today();
		whole(body);
		switch (`${method} ${what}${more ? `/${more}` : ""}`) {
			case "POST accounts": {
				const { name, type, opening_sen, date } = named(body);
				return {
					id: ledger.addAccount(book, name, type, opening_sen, date, now),
				};
			}
			case "PUT accounts":
				return ledger.change(
					book,
					"account",
					Number(id),
					named(body).name,
					body.archived,
				);
			case "POST accounts/balance":
				return ledger.setBalance(book, Number(id), body.actual_sen, now);
			case "POST categories":
				return ledger.addCategory(book, named(body).name, body.kind);
			case "PUT categories":
				return ledger.change(
					book,
					"category",
					Number(id),
					named(body).name,
					body.archived,
				);
			case "PUT budgets":
				if (body.limit_sen !== null && body.limit_sen <= 0)
					throw new Refused(FORM, 422);
				return ledger.setLimit(book, Number(id), body.month, body.limit_sen);
			case "POST entries": {
				const { entry_id, ...data } = body;
				ledger.add(book, data, now, entry_id);
				return null;
			}
			case "PUT entries": {
				const { version: known, ...data } = body;
				return ledger.edit(book, id, known, data, now);
			}
			case "DELETE entries":
				return ledger.remove(book, id, version);
			case "PUT plans":
				return plans.savePlan(book, id, version, named(body), now);
			case "DELETE plans":
				return plans.remove(book, "plan", id, version);
			case "POST plans/entries": {
				const { due, ...data } = body;
				return plans.record(book, id, due, data, now);
			}
			case "PUT plans/skip":
				return plans.skip(book, id, body.due);
			case "DELETE plans/skip":
				return plans.unskip(book, id, String(q.get("due")));
			case "PUT goals":
				if (!(body.target_sen > 0)) throw new Refused(FORM, 422);
				return plans.saveGoal(book, id, version, named(body), now);
			case "DELETE goals":
				return plans.remove(book, "goal", id, version);
			case "POST checks":
				return answer(book, body.key, body.keep);
		}
		throw new Refused("Something went wrong.", 404);
	};

	return async (
		method: string,
		url: string,
		body?: unknown,
	): Promise<unknown> => {
		const [path, query = ""] = url.split("?");
		const q = new URLSearchParams(query);
		return method === "GET"
			? read(path, q)
			: ((await book.change(() => write(method, path, q, body))) ?? null);
	};
}
