import { type ReactNode, useEffect, useId, useRef } from "react";
import type { Entry, Setup } from "./api";
import { dateWords, money } from "./money";

export function Dialog({
	title,
	onClose,
	children,
}: {
	title: string;
	onClose: () => void;
	children: ReactNode;
}) {
	const box = useRef<HTMLDialogElement>(null);
	const heading = useId();
	useEffect(() => {
		const node = box.current;
		node?.showModal();
		return () => node?.close();
	}, []);
	return (
		<dialog
			ref={box}
			aria-labelledby={heading}
			onCancel={(e: Event) => {
				e.preventDefault();
				onClose();
			}}
		>
			<header>
				<h2 id={heading}>{title}</h2>
				<button type="button" className="quiet" onClick={onClose}>
					Close
				</button>
			</header>
			{children}
		</dialog>
	);
}

export function Problem({ text }: { text: string }) {
	return text ? (
		<p role="alert" className="problem">
			{text}
		</p>
	) : null;
}

export function Field({
	label,
	hint,
	children,
}: {
	label: string;
	hint?: string;
	children: ReactNode;
}) {
	const box = useRef<HTMLDivElement>(null);
	const id = useId();
	const hintId = useId();
	// Tie the label and hint to whichever control was passed in.
	useEffect(() => {
		const control = box.current?.querySelector("input, select");
		control?.setAttribute("id", id);
		if (hint) control?.setAttribute("aria-describedby", hintId);
	}, [id, hintId, hint]);
	return (
		<div className="field" ref={box}>
			<label htmlFor={id}>{label}</label>
			{children}
			{hint ? <small id={hintId}>{hint}</small> : null}
		</div>
	);
}

export function AmountInput({
	value,
	onChange,
	required = true,
}: {
	value: string;
	onChange: (text: string) => void;
	required?: boolean;
}) {
	return (
		<span className="amount-input">
			<span aria-hidden="true">RM</span>
			<input
				inputMode="decimal"
				autoComplete="off"
				placeholder="0.00"
				required={required}
				value={value}
				onChange={(e: { target: HTMLInputElement }) => onChange(e.target.value)}
			/>
		</span>
	);
}

export function DateInput({
	value,
	onChange,
	today,
}: {
	value: string;
	onChange: (text: string) => void;
	today: string;
}) {
	return (
		<span className="date-input">
			<input
				type="date"
				required
				max={today}
				value={value}
				onChange={(e: { target: HTMLInputElement }) => onChange(e.target.value)}
			/>
			<button type="button" className="quiet" onClick={() => onChange(today)}>
				Today
			</button>
		</span>
	);
}

export function names(setup: Setup) {
	return {
		account: (id: number | null) =>
			setup.accounts.find((a) => a.id === id)?.name ?? "",
		category: (id: number | null) =>
			setup.categories.find((c) => c.id === id)?.name ?? "",
	};
}

export function entryLine(entry: Entry, setup: Setup) {
	const { account, category } = names(setup);
	const from = account(entry.account_id);
	const label = category(entry.category_id);
	switch (entry.kind) {
		case "transfer":
			return {
				title: entry.note || "Transfer",
				detail: [
					`${from} to ${account(entry.to_account_id)}`,
					entry.fee_sen
						? `includes ${money(entry.fee_sen)} ${label.toLowerCase()}`
						: "",
				],
				sen: 0,
			};
		case "refund":
			return {
				title: `Refund: ${entry.original_note || label}`,
				detail: [label, from, entry.original_note ? entry.note : ""],
				sen: entry.amount_sen,
			};
		case "opening":
			return {
				title: "Opening balance",
				detail: [from],
				sen: entry.amount_sen,
			};
		case "adjustment":
			return {
				title: "Balance adjustment",
				detail: [from],
				sen: entry.amount_sen,
			};
		default:
			return {
				title: entry.note || label,
				detail: [entry.note ? label : "", from],
				sen: entry.kind === "expense" ? -entry.amount_sen : entry.amount_sen,
			};
	}
}

export function EntryRows({
	entries,
	setup,
	onOpen,
}: {
	entries: Entry[];
	setup: Setup;
	onOpen: (entry: Entry) => void;
}) {
	return (
		<ul className="entries">
			{entries.map((entry) => {
				const { title, detail, sen } = entryLine(entry, setup);
				const sign = sen > 0 ? "+ " : sen < 0 ? "− " : "";
				return (
					<li key={entry.entry_id} className={entry.kind}>
						<button type="button" onClick={() => onOpen(entry)}>
							<span className="what">
								<strong>{title}</strong>
								<small>
									{[dateWords(entry.date), ...detail]
										.filter(Boolean)
										.join(" · ")}
								</small>
							</span>
							<span className="money">
								{sign}
								{money(Math.abs(sen || entry.amount_sen))}
							</span>
						</button>
					</li>
				);
			})}
		</ul>
	);
}
