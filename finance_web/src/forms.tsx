import { useState } from "react";
import {
	type Account,
	type AccountType,
	type Category,
	type Entry,
	type Kind,
	owes,
	type Setup,
	send,
	TYPES,
	useLoad,
	useSave,
} from "./api";
import { dateWords, money, parseSen, plain } from "./money";
import {
	AmountInput,
	DateInput,
	Dialog,
	entryLine,
	Field,
	names,
	Problem,
} from "./parts";

type Change = { target: HTMLInputElement & HTMLSelectElement };
type Submit = { preventDefault: () => void };
const BAD_AMOUNT = "Enter an amount such as 12.50.";

interface FormProps {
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

function CategorySelect({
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

const text = (id: number | null | undefined) => (id == null ? "" : String(id));

export function EntryForm({
	setup,
	onClose,
	onSaved,
	entry,
	account,
}: FormProps & { entry?: Entry; account?: number }) {
	const [id] = useState(() => entry?.entry_id ?? crypto.randomUUID());
	const [kind, setKind] = useState<Kind>(entry?.kind ?? "expense");
	const [amount, setAmount] = useState(entry ? plain(entry.amount_sen) : "");
	const [from, setFrom] = useState(text(entry?.account_id ?? account));
	const [to, setTo] = useState(text(entry?.to_account_id));
	const [category, setCategory] = useState(text(entry?.category_id));
	const [fee, setFee] = useState(entry?.fee_sen ? plain(entry.fee_sen) : "");
	const [date, setDate] = useState(entry?.date ?? "");
	const [note, setNote] = useState(entry?.note ?? "");
	const { busy, error, setError, run } = useSave();
	const refund = kind === "refund";
	const target = setup.accounts.find((a) => String(a.id) === to);
	const feeName = target?.type === "loan" ? "Loan interest" : "Fees";
	const feeCategory =
		category ||
		text(
			setup.categories.find(
				(c) => c.kind === "expense" && c.name === feeName && !c.archived,
			)?.id,
		);
	const hasFee = kind === "transfer" && fee.trim() !== "";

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
			if (entry)
				await send("PUT", `entries/${id}`, { ...body, version: entry.version });
			else await send("POST", "entries", { ...body, entry_id: id });
			onSaved("Saved");
		});
	};

	return (
		<Dialog
			title={entry ? (refund ? "Edit refund" : "Edit entry") : "Add entry"}
			onClose={onClose}
		>
			<form onSubmit={save}>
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
										setKind(k);
										setCategory("");
									}}
								/>
								<span>{k[0].toUpperCase() + k.slice(1)}</span>
							</label>
						))}
					</fieldset>
				)}
				<Field label={kind === "transfer" ? "Amount leaving" : "Amount"}>
					<AmountInput value={amount} onChange={setAmount} />
				</Field>
				<Field
					label={
						kind === "transfer"
							? "From"
							: kind === "expense"
								? "Paid from"
								: "Received in"
					}
				>
					<AccountSelect
						setup={setup}
						value={from}
						onChange={setFrom}
						allow={(a) => kind === "transfer" || a.type !== "loan"}
					/>
				</Field>
				{kind === "transfer" ? (
					<>
						<Field label="To">
							<AccountSelect
								setup={setup}
								value={to}
								onChange={setTo}
								allow={(a) => String(a.id) !== from}
							/>
						</Field>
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
									onChange={setCategory}
								/>
							</Field>
						) : null}
					</>
				) : refund ? null : (
					<Field label="Category">
						<CategorySelect
							setup={setup}
							kind={kind === "income" ? "income" : "expense"}
							value={category}
							onChange={setCategory}
						/>
					</Field>
				)}
				<Field label="Date">
					<DateInput value={date} onChange={setDate} today={setup.today} />
				</Field>
				<Field label="Note (optional)">
					<input
						value={note}
						maxLength={300}
						onChange={(e: Change) => setNote(e.target.value)}
					/>
				</Field>
				<Problem text={error} />
				<button type="submit" className="main" disabled={busy}>
					Save
				</button>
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
}: FormProps & { entry: Entry; onEdit: () => void; onRefund: () => void }) {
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
