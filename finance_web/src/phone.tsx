import { useCallback, useEffect, useState } from "react";
import { send, useSave } from "./api";
import { Problem } from "./parts";
import { qr } from "./qr";

interface Status {
	phone: {
		name: string;
		synced_at: string | null;
		problem: "differs" | "refused" | null;
	} | null;
	offer: {
		state: "waiting" | "asking" | "allowed";
		name: string | null;
		digits: string | null;
		link: string;
		seconds: number;
	} | null;
	addresses: string[];
}

export const moment = (at: string) =>
	new Date(at).toLocaleString("en-GB", {
		day: "numeric",
		month: "short",
		hour: "numeric",
		minute: "2-digit",
	});
export const spaced = (digits: string) =>
	`${digits.slice(0, 3)} ${digits.slice(3)}`;

function Code({ text }: { text: string }) {
	const rows = qr(text);
	const size = rows.length + 8;
	const path = rows
		.flatMap((row, y) =>
			row.map((dark, x) => (dark ? `M${x + 4} ${y + 4}h1v1h-1z` : "")),
		)
		.join("");
	return (
		<svg
			className="code"
			viewBox={`0 0 ${size} ${size}`}
			role="img"
			aria-label="Code to scan with your phone"
			shapeRendering="crispEdges"
		>
			<path fill="#fff" d={`M0 0h${size}v${size}h-${size}z`} />
			<path fill="#000" d={path} />
		</svg>
	);
}

/** Settings on the PC: pair a phone, see its last sync, remove it. */
export function PhoneSettings({
	onSaved,
}: {
	onSaved: (text: string) => void;
}) {
	const [status, setStatus] = useState<Status | null>(null);
	const [removing, setRemoving] = useState(false);
	const { busy, error, run } = useSave();
	const load = useCallback(
		() =>
			send("GET", "phone")
				.then((r) => r.json())
				.then(setStatus)
				.catch(() => undefined),
		[],
	);
	const pairing = Boolean(status?.offer);
	useEffect(() => {
		load();
		const timer = setInterval(load, pairing ? 1000 : 10_000);
		return () => clearInterval(timer);
	}, [load, pairing]);
	const ask = (method: string, path: string, body?: unknown, done?: string) =>
		run(async () => {
			await send(method, path, body);
			setRemoving(false);
			await load();
			if (done) onSaved(done);
		});
	if (!status) return null;
	const { phone, offer } = status;
	return (
		<section>
			<h2>Phone</h2>
			{phone ? (
				<>
					<p>
						<b>{phone.name}</b> has its own copy of your records.{" "}
						{phone.synced_at
							? `Last synced ${moment(phone.synced_at)}.`
							: "It has not synced yet."}{" "}
						It syncs when both are on your home Wi-Fi and this app is open.
					</p>
					{phone.problem ? (
						<Problem
							text={
								phone.problem === "differs"
									? "After the last sync, the two copies did not match. Remove the phone and pair it again."
									: "The last sync was refused, so nothing from it was saved here. Update both apps, then sync again."
							}
						/>
					) : null}
					{status.addresses.length ? (
						<p>
							<small>
								If the phone cannot find this PC, enter{" "}
								{status.addresses.join(" or ")} in its settings.
							</small>
						</p>
					) : null}
					{removing ? (
						<div className="actions">
							<p>
								Remove this phone? It can no longer sync. The copy on the phone
								stays there, so if it is lost, also erase it with Google's Find
								Hub.
							</p>
							<button
								type="button"
								className="danger"
								disabled={busy}
								onClick={() =>
									ask("DELETE", "phone", undefined, "Phone removed")
								}
							>
								Remove this phone
							</button>
							<button type="button" onClick={() => setRemoving(false)}>
								Keep it
							</button>
						</div>
					) : (
						<button type="button" onClick={() => setRemoving(true)}>
							Remove this phone
						</button>
					)}
				</>
			) : offer?.state === "asking" ? (
				<>
					<p>
						<b>{offer.name}</b> wants a copy of your records. Allow it only if
						the phone in your hand shows the same number.
					</p>
					<p className="money biggest">{spaced(offer.digits ?? "")}</p>
					<div className="actions">
						<button
							type="button"
							className="main"
							disabled={busy}
							onClick={() => ask("POST", "phone/decide", { allow: true })}
						>
							The numbers match
						</button>
						<button
							type="button"
							disabled={busy}
							onClick={() => ask("POST", "phone/decide", { allow: false })}
						>
							Refuse
						</button>
					</div>
				</>
			) : offer ? (
				<>
					<p>
						Scan this with your phone's camera. The phone needs the app
						installed and must be on the same Wi-Fi.
					</p>
					<Code text={offer.link} />
					<p>
						<small>
							If Windows asks, allow the app on private networks. This code
							works for {Math.ceil(offer.seconds / 60)} more{" "}
							{offer.seconds > 60 ? "minutes" : "minute"}.
						</small>
					</p>
					<button
						type="button"
						disabled={busy}
						onClick={() => ask("DELETE", "phone/offer")}
					>
						Cancel
					</button>
				</>
			) : (
				<>
					<p>
						Keep a second copy on your phone and use it anywhere. The two sync
						directly over your home Wi-Fi.
					</p>
					<button
						type="button"
						disabled={busy}
						onClick={() => ask("POST", "phone/offer")}
					>
						Pair a phone
					</button>
				</>
			)}
			<Problem text={error} />
		</section>
	);
}
