/** Dates as text, worked out in UTC so that no time zone can shift them. */
import { Refused } from "./changes";

const DAY = 86_400_000;
export const pad = (n: number, size = 2) => String(n).padStart(size, "0");
export const day = (y: number, m: number, d: number) =>
	`${pad(y, 4)}-${pad(m)}-${pad(d)}`;
export const daysIn = (y: number, m: number) =>
	new Date(Date.UTC(y, m, 0)).getUTCDate();
export const shift = (date: string, days: number) =>
	new Date(Date.parse(`${date}T00:00:00Z`) + days * DAY)
		.toISOString()
		.slice(0, 10);
export const between = (from: string, to: string) =>
	(Date.parse(`${to}T00:00:00Z`) - Date.parse(`${from}T00:00:00Z`)) / DAY;

export function real(text: unknown): string {
	const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(text));
	if (match) {
		const [y, m, d] = match.slice(1).map(Number);
		if (y > 0 && m >= 1 && m <= 12 && d >= 1 && d <= daysIn(y, m))
			return match[0];
	}
	throw new Refused("Enter a valid date.");
}

export function today(): string {
	const now = new Date();
	return day(now.getFullYear(), now.getMonth() + 1, now.getDate());
}
