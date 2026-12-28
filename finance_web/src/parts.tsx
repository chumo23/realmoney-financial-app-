import { type ReactNode, useEffect, useId, useRef, useState } from "react";
import type { AccountType, Entry, Setup } from "./api";
import { dateWords, money } from "./money";
import { shiftDay } from "./quick";

const ICONS = {
	home: "M4 11l8-7 8 7v8a1 1 0 0 1-1 1h-4v-6H9v6H5a1 1 0 0 1-1-1z",
	history: "M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01",
	statements: "M6 3h8l4 4v14H6zM9 12h6M9 16h6",
	budgets: "M12 4a8 8 0 1 0 8 8M12 8a4 4 0 1 0 4 4M12 12l7-7",
	accounts:
		"M4 7h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2zM4 7l11-3v3M16 13.5h.01",
	plans: "M5 6h14v14H5zM5 10h14M9 3v4M15 3v4M9 14h.01M13 14h.01",
	settings: "M4 7h9M17 7h3M4 17h3M11 17h9M15 5v4M9 15v4",
	game: "M4 20V9M10 20V4M16 20v-8M21 20H3",
	plus: "M12 5v14M5 12h14",
	food: "M6 3v6a2 2 0 0 0 4 0V3M8 3v18M17 3c-2 2-3 5-3 9h3v9",
	cart: "M3 4h3l2 11h9l2-8H7M9 19h.01M16 19h.01",
	car: "M4 16v-4l2-5h12l2 5v4zM4 12h16M7 18v-2M17 18v-2",
	bolt: "M13 3L6 13h5l-1 8 7-11h-5z",
	bag: "M6 8h12l1 12H5zM9 8V6a3 3 0 0 1 6 0v2",
	heart:
		"M12 19S5 15 5 9.5a3.5 3.5 0 0 1 7-1 3.5 3.5 0 0 1 7 1C19 15 12 19 12 19z",
	book: "M5 4h6v16H5zM13 4h6v16h-6z",
	shield: "M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6z",
	people:
		"M9 11a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM3 20a6 6 0 0 1 12 0M16 11a3 3 0 0 0 0-6M18 20a6 6 0 0 0-2-4.5",
	ticket: "M4 7h16v3a2 2 0 0 0 0 4v3H4v-3a2 2 0 0 0 0-4zM14 7v10",
	bank: "M4 10l8-5 8 5M6 10v7M10 10v7M14 10v7M18 10v7M4 20h16",
	tag: "M4 4h8l8 8-8 8-8-8zM8.5 8.5h.01",
	in: "M12 4v12M7 11l5 5 5-5M5 20h14",
	swap: "M5 8h13l-3-3M19 16H6l3 3",
	back: "M9 6l-5 5 5 5M4 11h10a5 5 0 0 1 0 10h-2",
	flag: "M6 21V4h11l-2 4 2 4H6",
};
export type IconName = keyof typeof ICONS;

export function Icon({ name, size = 20 }: { name: IconName; size?: number }) {
	return (
		<svg
			aria-hidden="true"
			className="icon"
			width={size}
			height={size}
			viewBox="0 0 24 24"
		>
			<path d={ICONS[name]} />
		</svg>
	);
}

const CATEGORY_ICONS: Record<string, IconName> = {
	Food: "food",
	Groceries: "cart",
	Transport: "car",
	Housing: "home",
	Utilities: "bolt",
	Health: "heart",
	Education: "book",
	Insurance: "shield",
	Family: "people",
	Shopping: "bag",
	Leisure: "ticket",
	"Loan interest": "bank",
	Fees: "bank",
};
/** Categories the person made or renamed get a plain tag. */
export const categoryIcon = (name: string, income = false): IconName =>
	income ? "in" : (CATEGORY_ICONS[name] ?? "tag");

/** The gradient class for each kind of account. */
export const shade = (type: AccountType) => `shade ${type}`;

export function Dialog({
	title,
	onClose,
	children,
	wide,
	medium,
}: {
	title: string;
	onClose: () => void;
	children: ReactNode;
	wide?: boolean;
	medium?: boolean;
}) {
	const box = useRef<HTMLDialogElement>(null);
	const heading = useId();
	useEffect(() => {
		const node = box.current;
		node?.showModal();
		node?.querySelector<HTMLElement>("[data-first]")?.focus();
		return () => node?.close();
	}, []);
	return (
		<dialog
			ref={box}
			className={wide ? "wide" : medium ? "medium" : undefined}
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

/** An amount that counts to its new value after a change. */
export function Figure({ sen }: { sen: number }) {
	const [shown, setShown] = useState(sen);
	const last = useRef<number>(sen);
	useEffect(() => {
		const from = last.current ?? sen;
		last.current = sen;
		if (from === sen || matchMedia("(prefers-reduced-motion: reduce)").matches)
			return setShown(sen);
		const began = performance.now();
		let frame = 0;
		const step = (now: number) => {
			const t = Math.min(Math.max((now - began) / 400, 0), 1);
			setShown(Math.round(from + (sen - from) * (1 - (1 - t) ** 3)));
			if (t < 1) frame = requestAnimationFrame(step);
		};
		frame = requestAnimationFrame(step);
		return () => cancelAnimationFrame(frame);
	}, [sen]);
	return <>{money(shown)}</>;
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

/** For things that happened, up to today. With `future`, for things still to come. */
export function DateInput({
	value,
	onChange,
	today,
	future,
	required = true,
}: {
	value: string;
	onChange: (text: string) => void;
	today: string;
	future?: boolean;
	required?: boolean;
}) {
	return (
		<span className="date-input">
			<input
				type="date"
				required={required}
				max={future ? undefined : today}
				value={value}
				onChange={(e: { target: HTMLInputElement }) => onChange(e.target.value)}
			/>
			{future ? null : (
				<>
					<button
						type="button"
						className="quiet"
						onClick={() => onChange(today)}
					>
						Today
					</button>
					<button
						type="button"
						className="quiet"
						onClick={() => onChange(shiftDay(today, -1))}
					>
						Yesterday
					</button>
				</>
			)}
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
				const icon: IconName =
					entry.kind === "transfer"
						? "swap"
						: entry.kind === "refund"
							? "back"
							: entry.kind === "opening" || entry.kind === "adjustment"
								? "flag"
								: categoryIcon(
										names(setup).category(entry.category_id),
										entry.kind === "income",
									);
				const sign = sen > 0 ? "+ " : sen < 0 ? "− " : "";
				return (
					<li key={entry.entry_id} className={entry.kind}>
						<button type="button" onClick={() => onOpen(entry)}>
							<Icon name={icon} />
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
