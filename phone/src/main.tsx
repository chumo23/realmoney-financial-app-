import {
	type ReactNode,
	useCallback,
	useEffect,
	useRef,
	useState,
} from "react";
import { createRoot } from "react-dom/client";
import { answerHere, useSave } from "../../finance_web/src/api";
import { App } from "../../finance_web/src/app";
import { serve } from "../../finance_web/src/local/service";
import { Field, Icon, Problem } from "../../finance_web/src/parts";
import { moment, spaced } from "../../finance_web/src/phone";
import { type Choice, Keep } from "./keep";
import { type Pc, pair, Trouble } from "./link";
import type { Native } from "./native";
import "./phone.css";

const { native }: { native: Native } =
	import.meta.env.MODE === "fake"
		? await import("./fake")
		: await import("./native");

/** Ask for the fingerprint again after this long in the background. */
const AWAY_MS = 60_000;
const SYNC_AFTER_SAVE_MS = 3_000;

const CHOICES: Record<Choice, { label: string; text: string }> = {
	merge: {
		label: "Combine both copies",
		text: "Keeps what is on this phone and what is on the PC. If you restored an old backup on the PC, newer entries from this phone come back.",
	},
	replace: {
		label: "Use the PC's records only",
		text: "Deletes the records on this phone and copies the PC's.",
	},
	fill: {
		label: "Copy this phone's records to the PC",
		text: "The PC has no entries yet, so it takes over everything from this phone.",
	},
};

function Lock({ children }: { children: ReactNode }) {
	return (
		<main className="gate">
			<Icon name="shield" size={40} />
			<h1>Real money</h1>
			{children}
		</main>
	);
}

function Phone() {
	const [state, setState] = useState<"locked" | "asking" | "open" | "unsafe">(
		"locked",
	);
	const [error, setError] = useState("");
	const [link, setLink] = useState<string | null>(null);
	const keep = useRef<Keep | null>(null);
	const left = useRef<number | null>(null);

	const unlock = useCallback(async () => {
		setState("asking");
		setError("");
		try {
			if (!(await native.locked())) return setState("unsafe");
			if (!(await native.unlock())) return setState("locked");
			keep.current ??= await Keep.open(
				await native.open(),
				native.post,
				native.name,
			);
			const { book } = keep.current;
			if (book) answerHere(serve(book));
			setState("open");
			keep.current.sync();
		} catch (e) {
			setError((e as Error).message);
			setState("locked");
		}
	}, []);
	useEffect(() => {
		native.onLink(setLink);
		native.onAway(
			() => {
				left.current ??= Date.now();
			},
			() => {
				const away = left.current ? Date.now() - left.current : 0;
				left.current = null;
				if (away >= AWAY_MS) setState((s) => (s === "open" ? "locked" : s));
				else keep.current?.sync();
			},
		);
		unlock();
	}, [unlock]);

	if (state === "unsafe")
		return (
			<Lock>
				<p role="alert">
					This phone has no screen lock. Set a PIN, fingerprint or face in
					Android's settings, then come back.
				</p>
				<button type="button" className="main" onClick={unlock}>
					Try again
				</button>
			</Lock>
		);
	if (state !== "open" || !keep.current)
		return (
			<Lock>
				<Problem text={error} />
				<button
					type="button"
					className="main"
					disabled={state === "asking"}
					onClick={unlock}
				>
					Unlock
				</button>
			</Lock>
		);
	return (
		<Inside keep={keep.current} link={link} onLinkUsed={() => setLink(null)} />
	);
}

function Inside({
	keep,
	link,
	onLinkUsed,
}: {
	keep: Keep;
	link: string | null;
	onLinkUsed: () => void;
}) {
	const [, redraw] = useState(0);
	useEffect(() => keep.watch(() => redraw((n) => n + 1)), [keep]);
	const revision = keep.book?.revision ?? 0;
	// Send new entries soon after they are saved, if the PC is near.
	useEffect(() => {
		if (!keep.waiting || !revision) return;
		const timer = setTimeout(() => keep.sync(), SYNC_AFTER_SAVE_MS);
		return () => clearTimeout(timer);
	}, [keep, revision]);
	if (link)
		return <Pairing key={link} keep={keep} link={link} onDone={onLinkUsed} />;
	if (!keep.book)
		return (
			<Lock>
				<p>
					Your records come from your PC. Open the finance app there, go to
					Settings, and choose Pair a phone. Then scan the code with this
					phone's camera.
				</p>
			</Lock>
		);
	return (
		<App
			news={revision}
			strip={<Strip keep={keep} />}
			settings={(onSaved) => <PcSettings keep={keep} onSaved={onSaved} />}
			onChange={() => redraw((n) => n + 1)}
		/>
	);
}

function Pairing({
	keep,
	link,
	onDone,
}: {
	keep: Keep;
	link: string;
	onDone: () => void;
}) {
	const [digits, setDigits] = useState("");
	const [error, setError] = useState("");
	const [choices, setChoices] = useState<Choice[]>([]);
	const [busy, setBusy] = useState(false);
	const pc = useRef<Pc | null>(null);
	const finish = useCallback(() => {
		if (keep.book) answerHere(serve(keep.book));
		onDone();
	}, [keep, onDone]);
	const latest = useRef(finish);
	latest.current = finish;
	useEffect(() => {
		let stopped = false;
		(async () => {
			try {
				const met = await pair(
					link,
					native.name,
					native.post,
					setDigits,
					() => stopped,
				);
				if (stopped) return;
				pc.current = met;
				const possible = await keep.meet(met);
				if (possible.length) setChoices(possible);
				else latest.current?.();
			} catch (e) {
				if (!stopped)
					setError(
						e instanceof Trouble
							? e.message
							: "Pairing did not work. Show a new code on the PC and scan it.",
					);
			}
		})();
		return () => {
			stopped = true;
		};
	}, [keep, link]);
	const choose = async (choice: Choice) => {
		if (!pc.current) return;
		setBusy(true);
		setError("");
		try {
			await keep.settle(pc.current, choice);
			latest.current?.();
		} catch (e) {
			setError(
				e instanceof Trouble
					? e.message
					: "That did not work. Nothing on this phone was changed.",
			);
		}
		setBusy(false);
	};
	return (
		<Lock>
			{choices.length ? (
				<>
					<p>This phone already has records. What should happen with them?</p>
					{choices.map((c) => (
						<div key={c} className="choice">
							<button
								type="button"
								className={c === "replace" ? "" : "main"}
								disabled={busy}
								onClick={() => choose(c)}
							>
								{CHOICES[c].label}
							</button>
							<small>{CHOICES[c].text}</small>
						</div>
					))}
				</>
			) : error ? null : digits ? (
				<>
					<p>Check that your PC shows this number, then allow it there.</p>
					<p className="money biggest">{spaced(digits)}</p>
				</>
			) : (
				<p role="status">Looking for your PC</p>
			)}
			<Problem text={error} />
			<button type="button" disabled={busy} onClick={onDone}>
				{error ? "Close" : "Cancel"}
			</button>
		</Lock>
	);
}

/** One quiet line above every screen, louder only when the person has to act. */
function Strip({ keep }: { keep: Keep }) {
	const { trouble, pc, waiting } = keep;
	if (!pc || (trouble && trouble.why !== "away"))
		return (
			<p className="notice">
				<a href="#settings">{pc ? "Sync stopped" : "Not paired with a PC"}</a>
			</p>
		);
	return (
		<p className="synced">
			<a href="#settings">
				{keep.busy
					? "Syncing"
					: `${keep.syncedAt ? `Synced ${moment(keep.syncedAt)}` : "Not synced yet"}${waiting ? ` · ${waiting} to send` : ""}`}
			</a>
		</p>
	);
}

const ADDRESS = /^\d{1,3}(\.\d{1,3}){3}(:\d{2,5})?$/;

function PcSettings({
	keep,
	onSaved,
}: {
	keep: Keep;
	onSaved: (text: string) => void;
}) {
	const [address, setAddress] = useState("");
	const { busy, error, run } = useSave();
	const { pc, trouble } = keep;
	const syncNow = async () => {
		await keep.sync();
		if (!keep.trouble) onSaved("Synced");
	};
	return (
		<section>
			<h2>Your PC</h2>
			{pc ? (
				<>
					<p>
						{keep.syncedAt
							? `Last synced ${moment(keep.syncedAt)}. `
							: "Not synced yet. "}
						Changes go straight between this phone and your PC on your home
						Wi-Fi, encrypted.
					</p>
					<Problem text={trouble?.message ?? ""} />
					<button
						type="button"
						className="main"
						disabled={keep.busy}
						onClick={syncNow}
					>
						{keep.busy ? "Syncing" : "Sync now"}
					</button>
					<form
						onSubmit={(e: { preventDefault: () => void }) => {
							e.preventDefault();
							run(async () => {
								if (!ADDRESS.test(address.trim()))
									throw new Error(
										"Enter the address as the PC shows it, like 192.168.1.10.",
									);
								await keep.setAddress(address.trim());
								await syncNow();
							});
						}}
					>
						<Field label="PC address, if it is not found">
							<input
								inputMode="decimal"
								value={address}
								onChange={(e: { target: HTMLInputElement }) =>
									setAddress(e.target.value)
								}
							/>
						</Field>
						<Problem text={error} />
						<button type="submit" disabled={busy || keep.busy}>
							Use this address
						</button>
					</form>
				</>
			) : (
				<>
					<Problem text={trouble?.message ?? ""} />
					<p>
						To sync again, open the finance app on your PC, choose Pair a phone
						in Settings, and scan the code with this phone's camera. Your
						records stay here until then.
					</p>
				</>
			)}
			<p>
				<small>Backups, restoring and erasing are done on the PC.</small>
			</p>
		</section>
	);
}

createRoot(document.getElementById("app") as HTMLElement).render(<Phone />);
