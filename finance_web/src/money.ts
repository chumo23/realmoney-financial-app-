/** Amounts are whole sen everywhere. Text is parsed digit by digit, never through decimals. */
export function parseSen(text: string): number | null {
	const match = /^(-?)(\d{1,10}|\d{1,3}(?:,\d{3}){1,3})(?:\.(\d{1,2}))?$/.exec(
		text.trim().replace(/^RM\s*/i, ""),
	);
	if (!match) return null;
	const sen =
		Number(match[2].replaceAll(",", "")) * 100 +
		Number((match[3] ?? "").padEnd(2, "0"));
	return match[1] && sen ? -sen : sen;
}

export function plain(sen: number): string {
	const size = Math.abs(sen);
	const ringgit = String(Math.floor(size / 100));
	return `${sen < 0 ? "-" : ""}${ringgit}.${String(size % 100).padStart(2, "0")}`;
}

export function money(sen: number): string {
	const [ringgit, rest] = plain(Math.abs(sen)).split(".");
	return `${sen < 0 ? "−" : ""}RM ${ringgit.replace(/\B(?=(\d{3})+$)/g, ",")}.${rest}`;
}

const MONTHS =
	"January February March April May June July August September October November December".split(
		" ",
	);

/** Dates stay as text (2026-12-24), so no time zone can shift them. */
export function dateWords(date: string): string {
	const [y, m, d] = date.split("-").map(Number);
	return `${d} ${MONTHS[m - 1].slice(0, 3)} ${y}`;
}

export function monthWords(month: string): string {
	const [y, m] = month.split("-").map(Number);
	return `${MONTHS[m - 1]} ${y}`;
}

export function shiftMonth(month: string, by: number): string {
	const [y, m] = month.split("-").map(Number);
	const n = y * 12 + (m - 1) + by;
	return `${String(Math.floor(n / 12)).padStart(4, "0")}-${String((n % 12) + 1).padStart(2, "0")}`;
}
