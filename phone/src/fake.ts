/** Stands in for the phone in browser tests: nothing is encrypted and a test plays the fingerprint and Wi-Fi. */
import type { Change } from "../../finance_web/src/local/changes";
import type { Files, Native } from "./native";

interface Hands {
	post?: (
		url: string,
		text: string,
	) => Promise<{ status: number; text: string }>;
	link?: (link: string) => void;
	away?: () => void;
	back?: () => void;
	noLock?: boolean;
	refuse?: boolean;
}
declare global {
	interface Window {
		phone: Hands;
	}
}
window.phone ??= {};
const hands = window.phone;

const load = (): Change[] =>
	JSON.parse(localStorage.getItem("changes") ?? "[]");
const files: Files = {
	load: async () => load(),
	append: async (changes) =>
		localStorage.setItem("changes", JSON.stringify([...load(), ...changes])),
	replace: async (changes, notes) => {
		localStorage.setItem("changes", JSON.stringify(changes));
		for (const [key, value] of Object.entries(notes))
			await files.keep(key, value);
	},
	note: async (key) => localStorage.getItem(`note ${key}`),
	keep: async (key, value) =>
		value === null
			? localStorage.removeItem(`note ${key}`)
			: localStorage.setItem(`note ${key}`, value),
};
export const native: Native = {
	locked: async () => !hands.noLock,
	unlock: async () => !hands.refuse,
	open: async () => files,
	post: (url, text) =>
		hands.post
			? hands.post(url, text)
			: Promise.reject(new Error("no network")),
	onLink: (follow) => {
		hands.link = follow;
	},
	onAway: (away, back) => {
		hands.away = away;
		hands.back = back;
	},
	name: "Test phone",
};
