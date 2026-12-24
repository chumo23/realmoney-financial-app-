import fc from "fast-check";
import { expect, test } from "vitest";
import { dateWords, money, parseSen, plain, shiftMonth } from "./money";

test("every amount survives being shown and read back", () => {
	fc.assert(
		fc.property(
			fc.integer({ min: -(10 ** 12) + 1, max: 10 ** 12 - 1 }),
			(sen) => {
				expect(parseSen(plain(sen))).toBe(sen);
				expect(parseSen(money(Math.abs(sen)))).toBe(Math.abs(sen));
			},
		),
	);
});

test("amounts as people type them", () => {
	expect(parseSen("12.5")).toBe(1250);
	expect(parseSen(" RM 1,234.05 ")).toBe(123405);
	expect(parseSen("0.29")).toBe(29);
	for (const bad of ["", "12.345", "1,23", "abc", "1e5", "12.", ".5", "--1"])
		expect(parseSen(bad)).toBeNull();
});

test("months and dates", () => {
	expect(shiftMonth("2026-12", 1)).toBe("2027-01");
	expect(shiftMonth("2026-01", -1)).toBe("2025-12");
	expect(dateWords("2026-12-04")).toBe("4 Dec 2026");
	expect(money(-123456)).toBe("−RM 1,234.56");
});
