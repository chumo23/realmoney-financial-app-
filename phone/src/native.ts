/** What the phone itself has to do: ask for the fingerprint, keep the encrypted file, reach the PC. */
import { App } from "@capacitor/app";
import { CapacitorHttp } from "@capacitor/core";
import { BiometricAuth } from "@aparajita/capacitor-biometric-auth";
import { CapacitorSQLite, SQLiteConnection } from "@capacitor-community/sqlite";
import type { Change } from "../../finance_web/src/local/changes";
import type { Post } from "./link";

export interface Native {
	/** Whether the phone has a screen lock at all. */
	locked(): Promise<boolean>;
	/** Ask for the fingerprint, face or phone PIN. */
	unlock(): Promise<boolean>;
	open(): Promise<Files>;
	post: Post;
	onLink(follow: (link: string) => void): void;
	onAway(away: () => void, back: () => void): void;
	readonly name: string;
}
export interface Files {
	load(): Promise<Change[]>;
	append(changes: Change[]): Promise<void>;
	/** Swap everything for another list, all or nothing. */
	replace(
		changes: Change[],
		notes: Record<string, string | null>,
	): Promise<void>;
	note(key: string): Promise<string | null>;
	keep(key: string, value: string | null): Promise<void>;
}

const FILE = "finance";
const TABLES = `
CREATE TABLE IF NOT EXISTS change (
	device TEXT NOT NULL, seq INTEGER NOT NULL, kind TEXT NOT NULL, item TEXT NOT NULL,
	deleted INTEGER NOT NULL, recorded_at TEXT NOT NULL, seen TEXT NOT NULL, data TEXT NOT NULL,
	PRIMARY KEY (device, seq)
);
CREATE TABLE IF NOT EXISTS note (key TEXT PRIMARY KEY, value TEXT NOT NULL);
`;
const INSERT =
	"INSERT INTO change (device, seq, kind, item, deleted, recorded_at, seen, data) VALUES (?, ?, ?, ?, ?, ?, ?, ?)";
const row = (c: Change) => ({
	statement: INSERT,
	values: [
		c.device,
		c.seq,
		c.kind,
		c.item,
		c.deleted,
		c.recorded_at,
		JSON.stringify(c.seen),
		JSON.stringify(c.data),
	],
});
const noted = ([key, value]: [string, string | null]) =>
	value === null
		? { statement: "DELETE FROM note WHERE key = ?", values: [key] }
		: {
				statement: "INSERT OR REPLACE INTO note VALUES (?, ?)",
				values: [key, value],
			};

async function open(): Promise<Files> {
	const sqlite = new SQLiteConnection(CapacitorSQLite);
	// The plugin keeps this key in storage that Android's keystore encrypts.
	if (!(await sqlite.isSecretStored()).result) {
		if ((await sqlite.isDatabase(FILE)).result)
			throw new Error(
				"The key for the records on this phone is gone. Clear the app's storage, then pair again.",
			);
		const key = crypto.getRandomValues(new Uint8Array(32));
		await sqlite.setEncryptionSecret(
			[...key].map((b) => b.toString(16).padStart(2, "0")).join(""),
		);
	}
	await sqlite.checkConnectionsConsistency();
	const db = (await sqlite.isConnection(FILE, false)).result
		? await sqlite.retrieveConnection(FILE, false)
		: await sqlite.createConnection(FILE, true, "secret", 1, false);
	await db.open();
	await db.execute(TABLES);
	return {
		load: async () =>
			(
				(await db.query("SELECT * FROM change ORDER BY device, seq")).values ??
				[]
			).map((r) => ({
				...r,
				seen: JSON.parse(r.seen),
				data: JSON.parse(r.data),
			})),
		append: async (changes) => {
			await db.executeSet(changes.map(row), true);
		},
		replace: async (changes, notes) => {
			await db.executeSet(
				[
					{ statement: "DELETE FROM change WHERE seq > ?", values: [0] },
					...changes.map(row),
					...Object.entries(notes).map(noted),
				],
				true,
			);
		},
		note: async (key) =>
			(await db.query("SELECT value FROM note WHERE key = ?", [key]))
				.values?.[0]?.value ?? null,
		keep: async (key, value) => {
			const { statement, values } = noted([key, value]);
			await db.run(statement, values, true);
		},
	};
}

// The phone's Back button: close an open form, else go back a screen, else leave the app.
App.addListener("backButton", ({ canGoBack }) => {
	const form = [...document.querySelectorAll("dialog[open]")].pop();
	if (form) form.dispatchEvent(new Event("cancel", { cancelable: true }));
	else if (canGoBack) history.back();
	else App.minimizeApp();
});

export const native: Native = {
	locked: async () => (await BiometricAuth.checkBiometry()).deviceIsSecure,
	unlock: () =>
		BiometricAuth.authenticate({
			reason: "Open your records",
			androidTitle: "Open your records",
			allowDeviceCredential: true,
			cancelTitle: "Cancel",
		}).then(
			() => true,
			() => false,
		),
	open,
	post: async (url, data) => {
		const answer = await CapacitorHttp.post({
			url,
			data,
			headers: { "Content-Type": "text/plain" },
			responseType: "text",
			connectTimeout: 4000,
			readTimeout: 60_000,
		});
		return { status: answer.status, text: String(answer.data) };
	},
	onLink: (follow) => {
		App.addListener("appUrlOpen", ({ url }) => follow(url));
		App.getLaunchUrl().then((opened) => opened && follow(opened.url));
	},
	onAway: (away, back) => {
		App.addListener("appStateChange", ({ isActive }) =>
			isActive ? back() : away(),
		);
	},
	name:
		/Android [\d.]+; ([^;)]+?)(?: Build|\)|;)/.exec(navigator.userAgent)?.[1] ??
		"Phone",
};
