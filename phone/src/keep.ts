/** The records on this phone and its link to the PC, between the screens and the encrypted file. */
import { Book, by, type Change } from "../../finance_web/src/local/changes";
import { fetchAll, fillPc, type Pc, type Post, sync, Trouble } from "./link";
import type { Files } from "./native";

/** What to do when a phone that already has records pairs with a PC. */
export type Choice = "merge" | "replace" | "fill";

export class Keep {
	book: Book | null = null;
	pc: Pc | null = null;
	/** Why the last sync did not work, if it did not. */
	trouble: Trouble | null = null;
	busy = false;
	private listeners = new Set<() => void>();
	private running: Promise<void> | null = null;

	private constructor(
		private files: Files,
		private post: Post,
		readonly name: string,
	) {}

	static async open(files: Files, post: Post, name: string): Promise<Keep> {
		const keep = new Keep(files, post, name);
		const me = await files.note("me");
		if (me) keep.book = new Book(me, await files.load(), files);
		const pc = await files.note("pc");
		keep.pc = pc ? JSON.parse(pc) : null;
		return keep;
	}

	watch(listener: () => void) {
		this.listeners.add(listener);
		return () => {
			this.listeners.delete(listener);
		};
	}
	private tell() {
		for (const listener of this.listeners) listener();
	}
	private async remember(pc: Pc | null) {
		await this.files.keep("pc", pc && JSON.stringify(pc));
		this.pc = pc;
	}

	/** The PC allowed this phone. Gives back the choices that make sense, or none when there was nothing to choose. */
	async meet(pc: Pc): Promise<Choice[]> {
		const theirs = await fetchAll(pc, this.post);
		if (!this.book) {
			await this.start(pc, theirs.changes);
			return [];
		}
		const mine = this.book.seen();
		if (!theirs.changes.some((c) => c.kind === "entry")) return ["fill"];
		return Object.keys(theirs.seen).some((device) => device in mine)
			? ["merge", "replace"]
			: ["replace"];
	}

	async settle(pc: Pc, choice: Choice): Promise<void> {
		if (choice === "replace")
			return this.start(pc, (await fetchAll(pc, this.post)).changes);
		if (choice === "fill" && this.book) await fillPc(this.book, pc, this.post);
		await this.remember(pc);
		await this.sync();
	}

	/** Begin with the PC's list, under a new device ID so that no change is ever numbered twice. */
	private async start(pc: Pc, theirs: Change[]) {
		const me = crypto.randomUUID();
		// Read everything before the file is touched, so that a bad list changes nothing here.
		const book = new Book(me, theirs, this.files);
		const list = [...theirs].sort(
			by(
				(c) => c.device,
				(c) => c.seq,
			),
		);
		await this.files.replace(list, { me, pc: JSON.stringify(pc) });
		this.book = book;
		this.pc = pc;
		await book.change(() => book.write("device", me, { name: this.name }));
		await this.sync();
	}

	/** One sync at a time. Problems are kept for the screens instead of thrown. */
	sync(): Promise<void> {
		this.running ??= this.attempt().finally(() => {
			this.running = null;
		});
		return this.running;
	}
	private async attempt() {
		if (!this.book || !this.pc) return;
		this.busy = true;
		this.tell();
		try {
			let next = await sync(this.book, this.pc, this.post);
			if (next.differs) next = await sync(this.book, next, this.post); // also tells the PC
			await this.remember(next);
			this.trouble = next.differs
				? new Trouble(
						"The two copies do not match. Remove this phone in the PC's settings and pair it again.",
						"differs",
					)
				: null;
		} catch (e) {
			this.trouble =
				e instanceof Trouble
					? e
					: new Trouble(
							"What the PC sent could not be read, so nothing from it was saved. Update both apps, then sync again.",
							"refused",
						);
			if (this.trouble.why === "removed") await this.remember(null);
		}
		this.busy = false;
		this.tell();
	}

	setAddress(address: string) {
		if (!this.pc) return Promise.resolve();
		const rest = this.pc.addresses.filter((a) => a !== address);
		return this.remember({
			...this.pc,
			addresses: [address, ...rest].slice(0, 4),
		});
	}
	/** How many of this phone's own changes the PC does not have yet. */
	get waiting() {
		return this.book && this.pc ? this.book.missing(this.pc.seen).length : 0;
	}
	get syncedAt() {
		return this.pc?.synced_at ?? null;
	}
}
