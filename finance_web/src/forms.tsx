import { type ReactNode, useId, useState } from "react";
import {
	type Account,
	type AccountType,
	type BudgetRow,
	type Category,
	type Entry,
	type Kind,
	owes,
	type Plan,
	type Setup,
	send,
	TYPES,
	useLoad,
	useSave,
} from "./api";
import { dateWords, money, parseSen, plain } from "./money";
import {
	AmountInput,
	categoryIcon,
	DateInput,
	Dialog,
	entryLine,
	Field,
	Icon,
	names,
	Problem,
	shade,
} from "./parts";
import { readQuick } from "./quick";

type Change = { target: HTMLInputElement & HTMLSelectElement };
type Submit = { preventDefault: () => void };
export const BAD_AMOUNT = "Enter an amount such as 12.50.";

export interface FormProps {
	setup: Setup;
	onClose: () => void;
	onSaved: (message: string) => void;
}

function AccountSelect({
	setup,
	value,
	onChange,
	allow,
}: {
	setup: Setup;
	value: string;
	onChange: (id: string) => void;
	allow: (account: Account) => boolean;
}) {
	return (
		<select
			required
			value={value}
			onChange={(e: Change) => onChange(e.target.value)}
		>
			<option value="">Choose</option>
			{setup.accounts
				.filter((a) => (!a.archived || String(a.id) === value) && allow(a))
				.map((a) => (
					<option key={a.id} value={a.id}>
						{a.name}
					</option>
				))}
		</select>
	);
}

export function CategorySelect({
	setup,
	kind,
	value,
	onChange,
}: {
	setup: Setup;
	kind: Category["kind"];
	value: string;
	onChange: (id: string) => void;
}) {
	return (
		<select
			required
			value={value}
			onChange={(e: Change) => onChange(e.target.value)}
		>
			<option value="">Choose</option>
			{setup.categories
				.filter(
					(c) => c.kind === kind && (!c.archived || String(c.id) === value),
				)
				.map((c) => (
					<option key={c.id} value={c.id}>
						{c.name}
					</option>
				))}
		</select>
	);
}

/** One tap per choice. Real radio buttons underneath, so the keyboard and "required" work as usual. */
function Tiles({
	legend,
	kind,
	children,
}: {
	legend: string;
	kind: string;
	children: ReactNode;
}) {
	return (
		<fieldset className={`tile-set ${kind}`}>
			<legend>{legend}</legend>
			<div>{children}</div>
		</fieldset>
	);
}

export function AccountTiles({
	setup,
	legend,
	value,
	onChange,
	allow,
}: {
	setup: Setup;
	legend: string;
	value: string;
	onChange: (id: string) => void;
	allow: (account: Account) => boolean;
}) {
	const group = useId();
	return (
		<Tiles legend={legend} kind="account-set">
			{setup.accounts
				.filter((a) => (!a.archived || String(a.id) === value) && allow(a))
				.map((a) => (
					<label key={a.id} className={shade(a.type)}>
						<input
							type="radio"
							required
							name={group}
							aria-label={a.name}
							checked={String(a.id) === value}
							onChange={() => onChange(String(a.id))}
						/>
						<span>{a.name}</span>
						<small className="money">{standing(a, a.balance_sen)}</small>
					</label>
				))}
		</Tiles>
	);
}

export function CategoryTiles({
	setup,
	kind,
	value,
	onChange,
}: {
	setup: Setup;
	kind: Category["kind"];
	value: string;
	onChange: (id: string) => void;
}) {
	const group = useId();
	return (
		<Tiles legend="Category" kind="category-set">
			{setup.categories
				.filter(
					(c) => c.kind === kind && (!c.archived || String(c.id) === value),
				)
				.map((c) => (
					<label key={c.id}>
						<input
							type="radio"
							required
							name={group}
							aria-label={c.name}
							checked={String(c.id) === value}
							onChange={() => onChange(String(c.id))}
						/>
						<Icon name={categoryIcon(c.name, kind === "income")} size={18} />
						<span>{c.name}</span>
					</label>
				))}
		</Tiles>
	);
}

/** A balance in words that suit the account: debts are "owed". */
const standing = (a: Account, sen: number) =>
	owes(a.type) && sen !== 0
		? `${money(Math.abs(sen))} ${sen < 0 ? "owed" : "in credit"}`
		: money(sen);

type Move = Pick<
	Entry,
	"kind" | "amount_sen" | "account_id" | "to_account_id" | "fee_sen"
>;
/** What one entry does to one account's balance. */
const effect = (e: Move, account: number) =>
	(e.account_id === account
		? e.kind === "expense" || e.kind === "transfer"
			? -e.amount_sen
			: e.amount_sen
		: 0) + (e.to_account_id === account ? e.amount_sen - e.fee_sen : 0);

export const text = (id: number | null | undefined) =>
	id == null ? "" : String(id);

/** Shows what saving will change, before it is saved. */
function Outcome({
	setup,
	move,
	entry,
	category,
	date,
}: {
	setup: Setup;
	move: Move;
	entry?: Entry;
	category: string;
	date: string;
}) {
	const month = (date || setup.today).slice(0, 7);
	const budgets = useLoad<BudgetRow[]>(`budgets?month=${month}`, 0);
	const after = (a: Account) =>
		a.balance_sen + effect(move, a.id) - (entry ? effect(entry, a.id) : 0);
	const spends = (e: Move) =>
		e.kind === "expense" ? e.amount_sen : e.kind === "transfer" ? e.fee_sen : 0;
	const cost = spends(move);
	const account = setup.accounts.find((a) => a.id === move.account_id);
	const target = setup.accounts.find((a) => a.id === move.to_account_id);
	const row =
		move.kind === "expense" || cost
			? budgets.data?.find((b) => String(b.id) === category && b.limit_sen)
			: undefined;
	const before =
		(row?.spent_sen ?? 0) -
		(entry &&
		String(entry.category_id) === category &&
		entry.date.startsWith(month)
			? spends(entry)
			: 0);
	const limit = row?.limit_sen ?? 1;
	const left = limit - before - cost;
	const width = (sen: number) =>
		`${Math.min(Math.max(sen / limit, 0), 1) * 100}%`;
	return (
		<section className="outcome" aria-label="After saving">
			<div className={`plate ${account ? shade(account.type) : "shade"}`}>
				<span>{account?.name ?? "No account chosen"}</span>
				<small className="money">
					{account
						? `Now ${standing(account, account.balance_sen)}`
						: "Choose an account to see its new balance."}
				</small>
				{account ? (
					<p>
						<small>After saving</small>
						<span className="money big">
							{standing(account, after(account))}
						</span>
					</p>
				) : null}
			</div>
			{account &&
			!owes(account.type) &&
			account.balance_sen >= 0 &&
			after(account) < 0 ? (
				<p className="warning">
					{account.name} would go below zero. You can still save it.
				</p>
			) : null}
			{row ? (
				<div className={left < 0 ? "budget over" : "budget"}>
					<span>{row.name} budget</span>
					<span className="money">
						{money(Math.abs(left))} {left < 0 ? "over" : "left"}
					</span>
					<div className="bar" aria-hidden="true">
						<div style={{ width: width(before + cost) }} />
						<div className="spent" style={{ width: width(before) }} />
					</div>
				</div>
			) : null}
			<p className="summary">
				{move.kind === "transfer"
					? `${target ? `${target.name} becomes ${standing(target, after(target))}. ` : ""}${
							cost
								? `Only the ${money(cost)} in fees or interest counts as spending.`
								: "Moving your own money does not count as spending."
						}`
					: move.kind === "income"
						? "Income counts in the month you receive it."
						: move.kind === "refund"
							? "A refund lowers the spending of the month you first paid."
							: "Spending counts on the day you choose, even on a card."}
			</p>
		</section>
	);
}

/** Where the interest or fee inside a transfer belongs, unless the person chose. */
export const usualFee = (setup: Setup, target?: Account) =>
	text(
		setup.categories.find(
			(c) =>
				c.kind === "expense" &&
				c.name === (target?.type === "loan" ? "Loan interest" : "Fees") &&
				!c.archived,
		)?.id,
	);

type Said = "kind" | "amount" | "from" | "to" | "category" | "date" | "note";

export function EntryForm({
	setup,
	onClose,
	onSaved,
	entry,
	account,
	typed = "",
	planned,
}: FormProps & {
	entry?: Entry;
	account?: number;
	typed?: string;
	planned?: { plan: Plan; due: string };
}) {
	const [id] = useState(() => entry?.entry_id ?? crypto.randomUUID());
	const [sentence, setSentence] = useState(typed);
	const [mine, setMine] = useState<Said[]>([]);
	const read = (words: string) => {
		const said = readQuick(words, setup);
		return {
			...said,
			from: said.from || text(account),
			// Nothing typed means nothing said about the date, so the person chooses it.
			date: words.trim() ? said.date : "",
		};
	};
	const start = entry ?? planned?.plan;
	const [fields, setFields] = useState<Record<Said, string>>(() => {
		if (!start) return read(typed);
		return {
			kind: start.kind,
			amount: plain(start.amount_sen),
			from: text(start.account_id),
			to: text(start.to_account_id),
			category: text(start.category_id),
			// A payment made early is dated today, not on its due date.
			date:
				entry?.date ??
				(planned && planned.due < setup.today ? planned.due : setup.today),
			note: entry?.note ?? planned?.plan.name ?? "",
		};
	});
	const [fee, setFee] = useState(start?.fee_sen ? plain(start.fee_sen) : "");
	const { busy, error, setError, run } = useSave();
	const { amount, from, to, category, date, note } = fields;
	const kind = fields.kind as Kind;
	/** A field the person set by hand is no longer changed by the sentence. */
	const set = (name: Said) => (value: string) => {
		setMine((old) => [...old, name]);
		setFields((old) => ({ ...old, [name]: value }));
	};
	const type = (words: string) => {
		setSentence(words);
		const said = read(words);
		setFields((old) => {
			const next = { ...old };
			for (const name of Object.keys(old) as Said[])
				if (!mine.includes(name)) next[name] = said[name];
			// A category belongs to one kind of entry.
			if (next.kind !== said.kind && !mine.includes("category"))
				next.category = "";
			return next;
		});
	};
	const refund = kind === "refund";
	const target = setup.accounts.find((a) => String(a.id) === to);
	const feeCategory = category || usualFee(setup, target);
	const hasFee = kind === "transfer" && fee.trim() !== "";
	const known = Math.max(parseSen(amount) ?? 0, 0);

	const save = (e: Submit) => {
		e.preventDefault();
		const sen = parseSen(amount);
		const feeSen = hasFee ? parseSen(fee) : 0;
		if (sen === null || feeSen === null) return setError(BAD_AMOUNT);
		const body = {
			kind,
			amount_sen: sen,
			date,
			note,
			account_id: Number(from),
			to_account_id: kind === "transfer" ? Number(to) : null,
			category_id:
				kind === "transfer"
					? hasFee
						? Number(feeCategory)
						: null
					: Number(category),
			fee_sen: feeSen,
			refund_of: entry?.refund_of ?? null,
		};
		run(async () => {
			if (entry) {
				await send("PUT", `entries/${id}`, { ...body, version: entry.version });
				return onSaved("Saved");
			}
			if (planned) {
				const { refund_of: _, ...payment } = body;
				await send("POST", `plans/${planned.plan.plan_id}/entries`, {
					...payment,
					due: planned.due,
				});
			} else await send("POST", "entries", { ...body, entry_id: id });
			const name =
				note || names(setup).category(body.category_id) || "Transfer";
			onSaved(`${name} saved, ${money(sen)}`);
		});
	};

	return (
		<Dialog
			title={
				entry
					? refund
						? "Edit refund"
						: "Edit entry"
					: planned
						? `Record ${planned.plan.name}, due ${dateWords(planned.due)}`
						: "Add entry"
			}
			onClose={onClose}
			wide
		>
			<form onSubmit={save} className="entry-form">
				{start ? null : (
					<div className="sentence">
						<Field label="Type it the way you would say it">
							<input
								data-first
								autoComplete="off"
								placeholder="Lunch 12.50"
								value={sentence}
								onChange={(e: Change) => type(e.target.value)}
							/>
						</Field>
					</div>
				)}
				<div className="details">
					<div className="first">
						<Field label={kind === "transfer" ? "Amount leaving" : "Amount"}>
							<AmountInput value={amount} onChange={set("amount")} />
						</Field>
						{refund ? null : (
							<fieldset className="choice">
								<legend>Type</legend>
								{(["expense", "income", "transfer"] as const).map((k) => (
									<label key={k}>
										<input
											type="radio"
											name="kind"
											checked={kind === k}
											onChange={() => {
												set("kind")(k);
												set("category")("");
											}}
										/>
										<span>{k[0].toUpperCase() + k.slice(1)}</span>
									</label>
								))}
							</fieldset>
						)}
					</div>
					{kind === "transfer" || refund ? null : (
						<CategoryTiles
							setup={setup}
							kind={kind === "income" ? "income" : "expense"}
							value={category}
							onChange={set("category")}
						/>
					)}
					<AccountTiles
						setup={setup}
						legend={
							kind === "transfer"
								? "From"
								: kind === "expense"
									? "Paid from"
									: "Received in"
						}
						value={from}
						onChange={set("from")}
						allow={(a) => kind === "transfer" || a.type !== "loan"}
					/>
					{kind === "transfer" ? (
						<>
							<AccountTiles
								setup={setup}
								legend="To"
								value={to}
								onChange={set("to")}
								allow={(a) => String(a.id) !== from}
							/>
							<div className="pair-fields">
								<Field
									label={
										target?.type === "loan"
											? "Interest included (optional)"
											: "Fees included (optional)"
									}
									hint="Only this part counts as spending."
								>
									<AmountInput value={fee} onChange={setFee} required={false} />
								</Field>
								{hasFee ? (
									<Field label="Category for that part">
										<CategorySelect
											setup={setup}
											kind="expense"
											value={feeCategory}
											onChange={set("category")}
										/>
									</Field>
								) : null}
							</div>
						</>
					) : null}
					<div className="pair-fields">
						<Field label="Date">
							<DateInput
								value={date}
								onChange={set("date")}
								today={setup.today}
							/>
						</Field>
						<Field label="Note (optional)">
							<input
								value={note}
								maxLength={300}
								onChange={(e: Change) => set("note")(e.target.value)}
							/>
						</Field>
					</div>
				</div>
				<div className="after">
					<Outcome
						setup={setup}
						entry={entry}
						date={date}
						category={kind === "transfer" ? feeCategory : category}
						move={{
							kind,
							amount_sen: known,
							account_id: Number(from),
							to_account_id: kind === "transfer" ? Number(to) : null,
							fee_sen: hasFee ? Math.max(parseSen(fee) ?? 0, 0) : 0,
						}}
					/>
					<Problem text={error} />
					<button type="submit" className="main" disabled={busy}>
						Save{known ? ` ${money(known)}` : ""}
					</button>
				</div>
			</form>
		</Dialog>
	);
}

export function RefundForm({
	setup,
	onClose,
	onSaved,
	entry,
}: FormProps & { entry: Entry }) {
	const [id] = useState(() => crypto.randomUUID());
	const [amount, setAmount] = useState("");
	const [account, setAccount] = useState(text(entry.account_id));
	const [date, setDate] = useState("");
	const { busy, error, setError, run } = useSave();
	const save = (e: Submit) => {
		e.preventDefault();
		const sen = parseSen(amount);
		if (sen === null) return setError(BAD_AMOUNT);
		run(async () => {
			await send("POST", "entries", {
				entry_id: id,
				kind: "refund",
				amount_sen: sen,
				account_id: Number(account),
				date,
				refund_of: entry.entry_id,
			});
			onSaved("Refund saved");
		});
	};
	return (
		<Dialog title="Record a refund" onClose={onClose}>
			<form onSubmit={save}>
				<p>
					For {entryLine(entry, setup).title}, {money(entry.amount_sen)} on{" "}
					{dateWords(entry.date)}. It lowers the spending of that month.
				</p>
				<Field label="Amount refunded">
					<AmountInput value={amount} onChange={setAmount} />
				</Field>
				<Field label="Received in">
					<AccountSelect
						setup={setup}
						value={account}
						onChange={setAccount}
						allow={(a) => a.type !== "loan"}
					/>
				</Field>
				<Field label="Date">
					<DateInput value={date} onChange={setDate} today={setup.today} />
				</Field>
				<Problem text={error} />
				<button type="submit" className="main" disabled={busy}>
					Save refund
				</button>
			</form>
		</Dialog>
	);
}

export function EntryDetails({
	setup,
	onClose,
	onSaved,
	entry,
	onEdit,
	onRefund,
	onRepeat,
}: FormProps & {
	entry: Entry;
	onEdit: () => void;
	onRefund: () => void;
	onRepeat: () => void;
}) {
	const [asking, setAsking] = useState(false);
	const versions = useLoad<Entry[]>(`entries/${entry.entry_id}/versions`, 0);
	const { busy, error, run } = useSave();
	const { title } = entryLine(entry, setup);
	const { account, category } = names(setup);
	const remove = () =>
		run(async () => {
			await send(
				"DELETE",
				`entries/${entry.entry_id}?version=${entry.version}`,
			);
			onSaved("Deleted");
		});
	const older = versions.data?.slice(1) ?? [];
	return (
		<Dialog title={title} onClose={onClose}>
			<dl>
				<dt>Amount</dt>
				<dd className="money">{money(entry.amount_sen)}</dd>
				<dt>Date</dt>
				<dd>{dateWords(entry.date)}</dd>
				<dt>{entry.to_account_id ? "From" : "Account"}</dt>
				<dd>{account(entry.account_id)}</dd>
				{entry.to_account_id ? (
					<>
						<dt>To</dt>
						<dd>{account(entry.to_account_id)}</dd>
					</>
				) : null}
				{entry.fee_sen ? (
					<>
						<dt>Fees or interest</dt>
						<dd className="money">{money(entry.fee_sen)}</dd>
					</>
				) : null}
				{entry.category_id ? (
					<>
						<dt>Category</dt>
						<dd>{category(entry.category_id)}</dd>
					</>
				) : null}
				{entry.note ? (
					<>
						<dt>Note</dt>
						<dd>{entry.note}</dd>
					</>
				) : null}
			</dl>
			{older.length ? (
				<details>
					<summary>Earlier versions ({older.length})</summary>
					<ul>
						{older.map((v) => (
							<li key={v.version}>
								{money(v.amount_sen)} · {dateWords(v.date)} ·{" "}
								{account(v.account_id)}
								{v.category_id ? ` · ${category(v.category_id)}` : ""}
								{v.note ? ` · ${v.note}` : ""}
							</li>
						))}
					</ul>
				</details>
			) : null}
			<Problem text={error} />
			{asking ? (
				<div className="actions">
					<p>Delete this entry? Balances and budgets will change.</p>
					<button
						type="button"
						className="danger"
						disabled={busy}
						onClick={remove}
					>
						Delete entry
					</button>
					<button type="button" onClick={() => setAsking(false)}>
						Keep it
					</button>
				</div>
			) : (
				<div className="actions">
					{entry.kind === "adjustment" ? null : (
						<button type="button" onClick={onEdit}>
							Edit
						</button>
					)}
					{entry.kind === "expense" ? (
						<button type="button" onClick={onRefund}>
							Record a refund
						</button>
					) : null}
					{["income", "expense", "transfer"].includes(entry.kind) ? (
						<button type="button" onClick={onRepeat}>
							Make it repeat
						</button>
					) : null}
					{entry.kind === "opening" ? null : (
						<button
							type="button"
							className="danger-quiet"
							onClick={() => setAsking(true)}
						>
							Delete
						</button>
					)}
				</div>
			)}
		</Dialog>
	);
}

const shown = (type: AccountType, sen: number) =>
	plain(owes(type) ? -sen || 0 : sen);

export function AccountForm({
	setup,
	onClose,
	onSaved,
	account,
}: FormProps & { account?: Account }) {
	const [name, setName] = useState(account?.name ?? "");
	const [type, setType] = useState<AccountType>(account?.type ?? "bank");
	const [opening, setOpening] = useState(
		account ? shown(account.type, account.opening.amount_sen) : "",
	);
	const [date, setDate] = useState(account?.opening.date ?? "");
	const { busy, error, setError, run } = useSave();
	const save = (e: Submit) => {
		e.preventDefault();
		const typed = parseSen(opening);
		if (typed === null) return setError(BAD_AMOUNT);
		const sen = owes(type) ? -typed || 0 : typed;
		run(async () => {
			if (account) {
				const old = account.opening;
				if (sen !== old.amount_sen || date !== old.date)
					await send("PUT", `entries/${old.entry_id}`, {
						kind: "opening",
						amount_sen: sen,
						date,
						account_id: account.id,
						version: old.version,
					});
				if (name !== account.name)
					await send("PUT", `accounts/${account.id}`, {
						name,
						archived: Boolean(account.archived),
					});
			} else
				await send("POST", "accounts", { name, type, opening_sen: sen, date });
			onSaved("Saved");
		});
	};
	return (
		<Dialog title={account ? "Edit account" : "Add account"} onClose={onClose}>
			<form onSubmit={save}>
				<Field label="Name" hint="For example, the bank's name.">
					<input
						required
						maxLength={60}
						value={name}
						onChange={(e: Change) => setName(e.target.value)}
					/>
				</Field>
				{account ? null : (
					<Field label="Type">
						<select
							value={type}
							onChange={(e: Change) => setType(e.target.value as AccountType)}
						>
							{Object.entries(TYPES).map(([key, label]) => (
								<option key={key} value={key}>
									{label}
								</option>
							))}
						</select>
					</Field>
				)}
				<Field
					label={
						owes(type) ? "Amount owed at the start" : "Balance at the start"
					}
					hint="This is not counted as income or spending. Enter 0 if there was none."
				>
					<AmountInput value={opening} onChange={setOpening} />
				</Field>
				<Field
					label="Starting date"
					hint="You can add entries from this date onwards."
				>
					<DateInput value={date} onChange={setDate} today={setup.today} />
				</Field>
				<Problem text={error} />
				<button type="submit" className="main" disabled={busy}>
					Save
				</button>
			</form>
		</Dialog>
	);
}

export function BalanceForm({
	onClose,
	onSaved,
	account,
}: Omit<FormProps, "setup"> & { account: Account }) {
	const [actual, setActual] = useState("");
	const { busy, error, setError, run } = useSave();
	const typed = parseSen(actual);
	const sen = typed === null ? null : owes(account.type) ? -typed || 0 : typed;
	const gap = sen === null ? 0 : sen - account.balance_sen;
	const save = (e: Submit) => {
		e.preventDefault();
		if (sen === null) return setError(BAD_AMOUNT);
		run(async () => {
			await send("POST", `accounts/${account.id}/balance`, { actual_sen: sen });
			onSaved(gap ? "Balance adjusted" : "The balance already matches");
		});
	};
	return (
		<Dialog title={`Match ${account.name}`} onClose={onClose}>
			<form onSubmit={save}>
				<p>
					The app shows{" "}
					{money(Number(parseSen(shown(account.type, account.balance_sen))))}
					{owes(account.type) ? " owed" : ""}. Enter what the account really
					shows today.
				</p>
				<Field label={owes(account.type) ? "Real amount owed" : "Real balance"}>
					<AmountInput value={actual} onChange={setActual} />
				</Field>
				{gap ? (
					<p>
						The difference of {money(Math.abs(gap))} will be recorded as an
						adjustment, not as income or spending. If you forgot an entry, add
						that instead.
					</p>
				) : null}
				<Problem text={error} />
				<button type="submit" className="main" disabled={busy}>
					Set balance
				</button>
			</form>
		</Dialog>
	);
}
