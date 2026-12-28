/** Pairing with the PC and swapping changes with it. The other half is finance/phone.py. */
import {
	type Book,
	type Change,
	by,
	now,
} from "../../finance_web/src/local/changes";
import { fingerprint } from "../../finance_web/src/local/checks";

/** Sends text to an address on the home network and gives back what it answered. */
export type Post = (
	url: string,
	text: string,
) => Promise<{ status: number; text: string }>;

export interface Pc {
	id: string;
	key: string;
	port: number;
	addresses: string[];
	/** What the PC is known to have. */
	seen: Record<string, number>;
	synced_at: string | null;
	/** After the last sync the two copies did not match, so syncing stopped. */
	differs: boolean;
}

/** A problem with words for the person. */
export class Trouble extends Error {
	constructor(
		message: string,
		readonly why: "away" | "removed" | "refused" | "differs" | "expired",
	) {
		super(message);
	}
}

type Bytes = Uint8Array<ArrayBuffer>;
const utf8 = (text: string) => new TextEncoder().encode(text) as Bytes;
function b64(data: Uint8Array): string {
	let text = "";
	for (let i = 0; i < data.length; i += 8192)
		text += String.fromCharCode(...data.subarray(i, i + 8192));
	return btoa(text)
		.replaceAll("+", "-")
		.replaceAll("/", "_")
		.replace(/=+$/, "");
}
const unb64 = (text: string): Bytes =>
	Uint8Array.from(atob(text.replaceAll("-", "+").replaceAll("_", "/")), (c) =>
		c.charCodeAt(0),
	);

async function derive(secret: Bytes, salt: Bytes, purpose: string, size = 32) {
	const key = await crypto.subtle.importKey("raw", secret, "HKDF", false, [
		"deriveBits",
	]);
	const bits = await crypto.subtle.deriveBits(
		{
			name: "HKDF",
			hash: "SHA-256",
			salt,
			info: utf8(`capitalworld ${purpose}`),
		},
		key,
		size * 8,
	);
	return new Uint8Array(bits);
}
const aes = (key: Bytes) =>
	crypto.subtle.importKey("raw", key, "AES-GCM", false, ["encrypt", "decrypt"]);

async function seal(key: Bytes, purpose: string, message: unknown) {
	const iv = crypto.getRandomValues(new Uint8Array(12));
	const sealed = await crypto.subtle.encrypt(
		{ name: "AES-GCM", iv, additionalData: utf8(purpose) },
		await aes(key),
		utf8(JSON.stringify(message)),
	);
	const all = new Uint8Array(12 + sealed.byteLength);
	all.set(iv);
	all.set(new Uint8Array(sealed), 12);
	return b64(all);
}
async function unseal(key: Bytes, purpose: string, text: string) {
	const data = unb64(text);
	const plain = await crypto.subtle.decrypt(
		{ name: "AES-GCM", iv: data.slice(0, 12), additionalData: utf8(purpose) },
		await aes(key),
		data.slice(12),
	);
	return JSON.parse(new TextDecoder().decode(plain));
}

const wait = (ms: number) => new Promise((done) => setTimeout(done, ms));
const AWAY =
	"Could not reach your PC. Open the finance app there and connect both to your home Wi-Fi. If you removed this phone there, pair it again.";

/** Try each known address and use the first that answers. */
async function reach(
	post: Post,
	pc: Pick<Pc, "addresses" | "port">,
	what: string,
	body: unknown,
) {
	const text = JSON.stringify(body);
	for (const address of pc.addresses) {
		const [host, port] = address.split(":");
		const answer = await post(
			`http://${host}:${port ?? pc.port}/${what}`,
			text,
		).catch(() => null);
		if (answer) return answer;
	}
	throw new Trouble(AWAY, "away");
}

/** Follow the code from the PC's screen. Shows the number to compare, then waits for the PC to allow it. */
export async function pair(
	link: string,
	name: string,
	post: Post,
	onDigits: (digits: string) => void,
	stopped: () => boolean = () => false,
	pause = 1500,
): Promise<Pc> {
	const q = new URLSearchParams(link.split("?")[1] ?? "");
	const secret = unb64(q.get("s") ?? "");
	const at = {
		addresses: (q.get("a") ?? "").split(",").filter(Boolean),
		port: Number(q.get("p")),
	};
	if (secret.length !== 16 || !at.addresses.length || !at.port)
		throw new Trouble("That is not a code from the finance app.", "refused");
	const mine = await crypto.subtle.generateKey(
		{ name: "ECDH", namedCurve: "P-256" },
		false,
		["deriveBits"],
	);
	const open = b64(
		new Uint8Array(await crypto.subtle.exportKey("raw", mine.publicKey)),
	);
	const code = await derive(secret, new Uint8Array(), "code");
	const hash = new Uint8Array(
		await crypto.subtle.digest(
			"SHA-256",
			new Uint8Array([...utf8("capitalworld offer"), ...secret]),
		),
	);
	const offer = [...hash.slice(0, 16)]
		.map((b) => b.toString(16).padStart(2, "0"))
		.join("");
	let key: Bytes | null = null;
	while (!stopped()) {
		const answer = await reach(post, at, "pair", {
			offer,
			sealed: await seal(code, "pair", { public: open, name }),
		});
		if (answer.status !== 200)
			throw new Trouble(
				"The PC refused, or the code ran out. Show a new code there and scan it.",
				"expired",
			);
		const told = await unseal(code, "paired", answer.text);
		if (!key) {
			const theirs = await crypto.subtle.importKey(
				"raw",
				unb64(told.public),
				{ name: "ECDH", namedCurve: "P-256" },
				false,
				[],
			);
			const shared = await crypto.subtle.deriveBits(
				{ name: "ECDH", public: theirs },
				mine.privateKey,
				256,
			);
			key = await derive(new Uint8Array(shared), secret, "key");
			const digits =
				new DataView((await derive(key, secret, "digits", 4)).buffer).getUint32(
					0,
				) % 1_000_000;
			onDigits(String(digits).padStart(6, "0"));
		}
		if (told.state === "allowed")
			return {
				...at,
				id: told.id,
				key: b64(key),
				seen: {},
				synced_at: null,
				differs: false,
			};
		await wait(pause);
	}
	throw new Trouble("Pairing was cancelled.", "expired");
}

interface Answer {
	seen: Record<string, number>;
	changes: Change[];
	fingerprint: string;
	addresses: string[];
}

async function ask(
	pc: Pc,
	post: Post,
	body: { seen: Record<string, number>; changes: Change[]; fill?: boolean },
) {
	const id = crypto.randomUUID();
	const key = unb64(pc.key);
	const answer = await reach(post, pc, "sync", {
		phone: pc.id,
		sealed: await seal(key, "sync", { ...body, ask: id, differs: pc.differs }),
	});
	if (answer.status !== 200)
		throw new Trouble(
			"The PC no longer knows this phone. Pair it again in the PC's settings.",
			"removed",
		);
	const told = await unseal(key, "synced", answer.text).catch(() => null);
	if (told?.to !== id) throw new Trouble(AWAY, "away"); // not an answer to this request
	if (told.refused)
		throw new Trouble(
			"The PC could not take these changes. Update both apps, then sync again.",
			"refused",
		);
	return told as Answer;
}

/** Everything the PC has, for a phone that is starting or starting again. */
export async function fetchAll(pc: Pc, post: Post): Promise<Answer> {
	return ask(pc, post, { seen: {}, changes: [] });
}

/** Give a new, empty PC this phone's records. */
export async function fillPc(book: Book, pc: Pc, post: Post): Promise<void> {
	await ask(pc, post, {
		seen: book.seen(),
		changes: book.missing({}),
		fill: true,
	});
}

/** Swap changes and check that both copies agree. Gives back what to remember about the PC. */
export async function sync(book: Book, pc: Pc, post: Post): Promise<Pc> {
	const answer = await ask(pc, post, {
		seen: book.seen(),
		changes: book.missing(pc.seen),
	});
	await book.bringIn(answer.changes);
	const mark = book.revision;
	const print = await fingerprint(book);
	const list = (seen: Record<string, number>) =>
		JSON.stringify(Object.entries(seen).sort(by(([d]) => d)));
	// An entry added on the phone during the sync is not on the PC yet, so only equal lists are compared.
	const comparable =
		book.revision === mark && list(book.seen()) === list(answer.seen);
	return {
		...pc,
		seen: answer.seen,
		addresses: [...new Set([...answer.addresses, ...pc.addresses])].slice(0, 4),
		synced_at: now(),
		differs: comparable ? print !== answer.fingerprint : pc.differs,
	};
}
