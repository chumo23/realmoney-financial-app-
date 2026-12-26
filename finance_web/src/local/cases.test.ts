import { afterEach, expect, test, vi } from "vitest";
import cases from "./cases.json";
import { Book, type Change } from "./changes";
import { fingerprint } from "./checks";
import { serve } from "./service";

type Asked = {
	method: string;
	path: string;
	body: unknown;
	status: number;
	answer: unknown;
};
const disk = { append: async () => {} };
const ME = "00000000-0000-4000-8000-000000000000";

afterEach(() => vi.restoreAllMocks());

/** Leave out what may differ: times, made-up account IDs, and version numbers after a merge. */
function plain(value: unknown, merged: boolean): unknown {
	if (Array.isArray(value)) {
		const list = value.map((v) => plain(v, merged));
		return value[0]?.key && value[0]?.type
			? list.sort((a, b) =>
					(a as { key: string }).key < (b as { key: string }).key ? -1 : 1,
				)
			: list;
	}
	if (value === null || typeof value !== "object") return value;
	const skip = [
		"recorded_at",
		"currency",
		"uid",
		"began",
		"created_at",
		"deleted",
	];
	if (merged) skip.push("version");
	return Object.fromEntries(
		Object.entries(value)
			.filter(([k]) => !skip.includes(k))
			.map(([k, v]) => [k, plain(v, merged)]),
	);
}

async function agrees(book: Book, asked: Asked[], merged: boolean) {
	const ask = serve(book, () => cases.today);
	for (const [n, q] of asked.entries()) {
		const where = `${n}: ${q.method} ${q.path} ${JSON.stringify(q.body)}`;
		const before = book.changes.length;
		try {
			const got = await ask(q.method, q.path, q.body);
			expect({ status: 200, answer: plain(got, merged) }, where).toEqual({
				status: q.status,
				answer: plain(q.answer, merged),
			});
		} catch (e) {
			if ((e as Error).name === "AssertionError") throw e;
			const { status, message } = e as Error & { status: number };
			expect({ status, answer: { error: message } }, where).toEqual({
				status: q.status,
				answer: q.answer,
			});
			expect(book.changes.length, where).toBe(before);
		}
	}
}

test.each(cases.merged.map((c, n) => [n, c] as const))(
	"merged records %i read the same as on the PC",
	async (_, c) => {
		const book = new Book(ME, [], disk);
		await book.bringIn(c.changes as unknown as Change[]);
		expect(await fingerprint(book)).toBe(c.fingerprint);
		await agrees(book, c.asked, true);
	},
);

test.each(cases.replayed.map((c, n) => [n, c] as const))(
	"use %i is answered the same as on the PC",
	async (_, c) => {
		let made = 0;
		vi.spyOn(crypto, "randomUUID").mockImplementation(
			() =>
				`${(++made).toString(16).padStart(8, "0")}-0000-4000-8000-000000000000`,
		);
		await agrees(
			new Book(ME, c.changes as unknown as Change[], disk),
			c.asked,
			false,
		);
	},
);

test("a change that cannot be saved is undone", async () => {
	const book = new Book(ME, cases.replayed[0].changes as unknown as Change[], {
		append: () => Promise.reject(new Error("disk full")),
	});
	const before = await fingerprint(book);
	await expect(
		serve(book)("POST", "accounts", {
			name: "Bank",
			type: "bank",
			opening_sen: 1,
			date: "2026-01-01",
		}),
	).rejects.toThrow("disk full");
	expect(await fingerprint(book)).toBe(before);
	expect(book.seen()[ME]).toBeUndefined();
});
