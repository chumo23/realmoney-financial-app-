import { useEffect, useRef, useState } from "react";
import { send, useSave } from "./api";
import { Problem } from "./parts";

interface Status {
	running: boolean;
	url: string | null;
}

/** Where the game can be shown from. Null until known, and while the game is not installed. */
export function useGame(wanted: boolean, shown: boolean): Status | null {
	const [status, setStatus] = useState<Status | null>(null);
	const ready = Boolean(status?.running && status.url);
	useEffect(() => {
		if (!wanted) return;
		const look = () =>
			send("GET", "play")
				.then((r) => r.json())
				.then(setStatus)
				.catch(() => undefined);
		look();
		const timer = setInterval(look, shown && !ready ? 500 : 5000);
		return () => clearInterval(timer);
	}, [wanted, shown, ready]);
	return status;
}

/** Tells the app that this window is open. It stops by itself after the last one closes. */
export function useHeldOpen(wanted: boolean) {
	useEffect(() => {
		if (!wanted) return;
		send("GET", "open")
			.then(async (r) => {
				const reader = r.body?.getReader();
				while (reader && !(await reader.read()).done);
			})
			.catch(() => undefined);
	}, [wanted]);
}

/**
 * The game is another program with its own address, shown in a frame over the whole window. The two pages
 * exchange three words and nothing else: "shown" goes in, "money" and "settings" come out.
 */
export function GameFrame({
	status,
	shown,
	back,
}: {
	status: Status;
	shown: boolean;
	back: string;
}) {
	const frame = useRef<HTMLIFrameElement | null>(null);
	const [opened, setOpened] = useState(false);
	const { busy, error, run } = useSave();
	const url = status.running ? status.url : null;
	const origin = url ? new URL(url).origin : "";
	useEffect(() => {
		if (!shown) return;
		setOpened(true);
		if (!origin) return;
		frame.current?.contentWindow?.postMessage("shown", origin);
		frame.current?.focus();
	}, [shown, origin]);
	useEffect(() => {
		const hear = (e: MessageEvent) => {
			if (!origin || e.origin !== origin) return;
			if (e.source !== frame.current?.contentWindow) return;
			if (e.data === "money") location.hash = back;
			if (e.data === "settings") location.hash = "settings";
		};
		addEventListener("message", hear);
		return () => removeEventListener("message", hear);
	}, [origin, back]);
	if (url && (opened || shown))
		return (
			<iframe
				ref={frame}
				className="game"
				title="Virtual economy"
				src={url}
				hidden={!shown}
			/>
		);
	if (!shown) return null;
	return (
		<main>
			<h1>Virtual economy</h1>
			{status.running ? (
				<p role="status">Opening the game…</p>
			) : (
				<>
					<p>The game has stopped. It was saved after your last action.</p>
					<Problem text={error} />
					<div className="actions">
						<button
							type="button"
							className="main"
							disabled={busy}
							onClick={() =>
								run(async () => {
									await send("POST", "play");
								})
							}
						>
							Start it again
						</button>
					</div>
				</>
			)}
			<p>
				<a href={`#${back}`}>Back to your money</a>
			</p>
		</main>
	);
}
