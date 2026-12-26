import fc from "fast-check";
import { expect, test } from "vitest";
import type { Account, AccountType, Setup } from "./api";
import { type Quick, readQuick, shiftDay } from "./quick";

const accounts = (
	[
		[1, "Bank A", "bank"],
		[2, "E-wallet", "ewallet"],
		[3, "Cash", "cash"],
		[4, "Card 2", "card"],
		[5, "Study loan", "loan"],
		[6, "Savings", "savings"],
	] as [number, string, AccountType][]
).map(([id, name, type]) => ({ id, name, type, archived: 0 }) as Account);
const setup: Setup = {
	today: "2026-12-26",
	accounts,
	categories: [
		{ id: 10, name: "Food", kind: "expense", archived: 0 },
		{ id: 11, name: "Transport", kind: "expense", archived: 0 },
		{ id: 12, name: "Shopping", kind: "expense", archived: 1 },
		{ id: 13, name: "Pet care", kind: "expense", archived: 0 },
		{ id: 20, name: "Salary", kind: "income", archived: 0 },
	],
};
const cases: [string, Partial<Quick>][] = [
	[
		"Lunch RM12.50 e-wallet",
		{
			kind: "expense",
			amount: "12.50",
			from: "2",
			category: "10",
			date: "2026-12-26",
			note: "Lunch",
		},
	],
	[
		"petrol 60 from Card 2 yesterday",
		{
			amount: "60",
			from: "4",
			category: "11",
			date: "2026-12-25",
			note: "Petrol",
		},
	],
	["salary 3,800 bank", { kind: "income", amount: "3,800", category: "20" }],
	["top up 80 e-wallet", { kind: "transfer", to: "2", from: "1" }],
	["withdraw 60 from bank to cash", { kind: "transfer", from: "1", to: "3" }],
	["bank a to savings 300", { kind: "transfer", from: "1", to: "6" }],
	["card 2 bill 200 bank", { kind: "transfer", from: "1", to: "4" }],
	["pay 350 to loan from bank", { kind: "transfer", from: "1", to: "5" }],
	["pet care 45 cash 3 dec", { category: "13", date: "2026-12-03" }],
	["dinner 20 on 28/12", { amount: "20", date: "2025-12-28" }],
	["shoes 90", { category: "", amount: "90", from: "" }],
	["lunch 12.345", { amount: "12.345" }],
	["", { amount: "", note: "", category: "" }],
];
test.each(cases)("reads %s", (typed, expected) => {
	expect(readQuick(typed, setup)).toMatchObject(expected);
});

test("two accounts of one type are never guessed between", () => {
	const two = {
		...setup,
		accounts: [...accounts, { ...accounts[0], id: 7, name: "Bank B" }],
	};
	expect(readQuick("lunch 5 bank", two).from).toBe("");
	expect(readQuick("lunch 5 bank b", two).from).toBe("7");
});

test("any text is read without failing, and never gives a future date", () => {
	fc.assert(
		fc.property(fc.string({ unit: "grapheme" }), (typed) => {
			const found = readQuick(typed, setup);
			expect(found.date <= setup.today).toBe(true);
			expect(found.note.length).toBeLessThanOrEqual(300);
		}),
	);
	expect(shiftDay("2026-01-01", -1)).toBe("2025-12-31");
});
