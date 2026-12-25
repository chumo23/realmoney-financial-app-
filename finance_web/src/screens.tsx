import { useState } from "react";
import {
	type Account,
	type BudgetRow,
	type Category,
	type Entry,
	type EntryList,
	type Line,
	type MonthRow,
	owes,
	type Setup,
	type StatementData,
	send,
	TYPES,
	useLoad,
	useSave,
} from "./api";
import { AccountForm, BalanceForm } from "./forms";
import { money, monthWords, parseSen, plain, shiftMonth } from "./money";
import { AmountInput, Dialog, EntryRows, Field, Problem } from "./parts";

type Change = { target: HTMLInputElement & HTMLSelectElement };
type Submit = { preventDefault: () => void };

export interface ScreenProps {
	setup: Setup;
	stamp: number;
	onSaved: (message: string) => void;
	onOpen: (entry: Entry) => void;
}

const HAVE = ["bank", "ewallet", "cash"];
const sum = (accounts: Account[], types: string[]) =>
	accounts
		.filter((a) => types.includes(a.type))
		.reduce((total, a) => total + a.balance_sen, 0);

function Owed({ sen }: { sen: number }) {
	return (
		<>
			{money(Math.abs(sen))}
			{sen > 0 ? <small> in credit</small> : null}
		</>
	);
}

function BudgetBar({ row }: { row: BudgetRow }) {
	const limit = row.limit_sen ?? 0;
	const left = limit - row.spent_sen;
	const share = Math.min(Math.max(row.spent_sen / limit, 0), 1);
	return (
		<div className={left < 0 ? "budget over" : "budget"}>
			<span>{row.name}</span>
			<span className="money">
				{left < 0
					? `${money(-left)} over ${money(limit)}`
					: `${money(left)} left of ${money(limit)}`}
			</span>
			<div className="bar" aria-hidden="true">
				<div style={{ width: `${share * 100}%` }} />
			</div>
		</div>
	);
}

export function Home({ setup, stamp, onSaved, onOpen }: ScreenProps) {
	const [adding, setAdding] = useState(false);
	const month = setup.today.slice(0, 7);
	const budgets = useLoad<BudgetRow[]>(`budgets?month=${month}`, stamp);
	const recent = useLoad<EntryList>("entries?limit=6", stamp);
	const open = setup.accounts.filter((a) => !a.archived);
	const limited = budgets.data?.filter((b) => b.limit_sen) ?? [];
	if (!open.length)
		return (
			<section className="empty">
				<h1>Start with one account</h1>
				<p>Add a bank account, e-wallet or cash, with what is in it now.</p>
				<button type="button" className="main" onClick={() => setAdding(true)}>
					Add account
				</button>
				{adding ? (
					<AccountForm
						setup={setup}
						onClose={() => setAdding(false)}
						onSaved={(m) => {
							setAdding(false);
							onSaved(m);
						}}
					/>
				) : null}
			</section>
		);
	const owed = (type: "card" | "loan", label: string) =>
		open.some((a) => a.type === type) ? (
			<div>
				<h2>{label}</h2>
				<p className="money big">
					<Owed sen={sum(open, [type])} />
				</p>
			</div>
		) : null;
	return (
		<>
			<h1 className="hidden">Home</h1>
			<section className="card">
				<div className="totals">
					<div>
						<h2>Money you have</h2>
						<p className="money biggest">{money(sum(open, HAVE))}</p>
					</div>
					{owed("card", "Owed on cards")}
					{owed("loan", "Owed on loans")}
					{open.some((a) => a.type === "savings") ? (
						<div>
							<h2>Savings, at what you put in</h2>
							<p className="money big">{money(sum(open, ["savings"]))}</p>
						</div>
					) : null}
				</div>
				<ul className="places">
					{open
						.filter((a) => HAVE.includes(a.type))
						.map((a) => (
							<li key={a.id}>
								<a href={`#accounts/${a.id}`}>{a.name}</a>
								<span className="money">{money(a.balance_sen)}</span>
								{a.balance_sen < 0 ? (
									<small>Below zero. An entry may be missing.</small>
								) : null}
							</li>
						))}
				</ul>
			</section>
			<div className="columns">
				<section>
					<h2>Budgets, {monthWords(month)}</h2>
					<Problem text={budgets.error} />
					{limited.map((b) => (
						<BudgetBar key={b.id} row={b} />
					))}
					{budgets.data && !limited.length ? (
						<p>
							No limits yet. <a href="#budgets">Set a budget</a>
						</p>
					) : null}
				</section>
				<section>
					<h2>Recent entries</h2>
					<Problem text={recent.error} />
					{recent.data ? (
						<EntryRows
							entries={recent.data.entries}
							setup={setup}
							onOpen={onOpen}
						/>
					) : null}
				</section>
			</div>
		</>
	);
}

function MonthPicker({
	month,
	onChange,
	last,
}: {
	month: string;
	onChange: (month: string) => void;
	last?: string;
}) {
	return (
		<div className="picker">
			<button type="button" onClick={() => onChange(shiftMonth(month, -1))}>
				Previous
			</button>
			<strong aria-live="polite">{monthWords(month)}</strong>
			<button
				type="button"
				disabled={last !== undefined && month >= last}
				onClick={() => onChange(shiftMonth(month, 1))}
			>
				Next
			</button>
		</div>
	);
}

export function History({ setup, stamp, onOpen }: ScreenProps) {
	const now = setup.today.slice(0, 7);
	const [period, setPeriod] = useState("month");
	const [month, setMonth] = useState(now);
	const [category, setCategory] = useState("");
	const [account, setAccount] = useState("");
	const [search, setSearch] = useState("");
	const [limit, setLimit] = useState(100);
	const year = month.slice(0, 4);
	const query = new URLSearchParams({ limit: String(limit) });
	if (period !== "all") {
		query.set("start", period === "month" ? `${month}-01` : `${year}-01-01`);
		query.set("end", period === "month" ? `${month}-31` : `${year}-12-31`);
	}
	if (category) query.set("category", category);
	if (account) query.set("account", account);
	if (search.trim()) query.set("text", search.trim());
	const list = useLoad<EntryList>(`entries?${query}`, stamp);
	const months = useLoad<MonthRow[]>(`months?year=${year}`, stamp);
	const most = Math.max(
		1,
		...(months.data ?? []).flatMap((m) => [m.income_sen, m.spent_sen]),
	);
	return (
		<>
			<h1>History</h1>
			<div className="filters">
				<Field label="Show">
					<select
						value={period}
						onChange={(e: Change) => setPeriod(e.target.value)}
					>
						<option value="month">One month</option>
						<option value="year">One year</option>
						<option value="all">Everything</option>
					</select>
				</Field>
				<Field label="Category">
					<select
						value={category}
						onChange={(e: Change) => setCategory(e.target.value)}
					>
						<option value="">All</option>
						{(["expense", "income"] as const).map((kind) => (
							<optgroup
								key={kind}
								label={kind === "expense" ? "Spending" : "Income"}
							>
								{setup.categories
									.filter((c) => c.kind === kind)
									.map((c) => (
										<option key={c.id} value={c.id}>
											{c.name}
										</option>
									))}
							</optgroup>
						))}
					</select>
				</Field>
				<Field label="Account">
					<select
						value={account}
						onChange={(e: Change) => setAccount(e.target.value)}
					>
						<option value="">All</option>
						{setup.accounts.map((a) => (
							<option key={a.id} value={a.id}>
								{a.name}
							</option>
						))}
					</select>
				</Field>
				<Field label="Search notes">
					<input
						type="search"
						value={search}
						onChange={(e: Change) => setSearch(e.target.value)}
					/>
				</Field>
			</div>
			{period === "month" ? (
				<MonthPicker month={month} onChange={setMonth} last={now} />
			) : null}
			{period === "year" ? (
				<>
					<div className="picker">
						<button
							type="button"
							onClick={() => setMonth(shiftMonth(month, -12))}
						>
							Previous
						</button>
						<strong aria-live="polite">{year}</strong>
						<button
							type="button"
							disabled={year >= now.slice(0, 4)}
							onClick={() => {
								const next = shiftMonth(month, 12);
								setMonth(next > now ? now : next);
							}}
						>
							Next
						</button>
					</div>
					<table>
						<caption>Every category and account, by month</caption>
						<thead>
							<tr>
								<th scope="col">Month</th>
								<th scope="col">Income</th>
								<th scope="col">Spending</th>
								<th scope="col">Difference</th>
							</tr>
						</thead>
						<tbody>
							{(months.data ?? [])
								.filter((m) => m.month <= now)
								.map((m) => (
									<tr key={m.month}>
										<th scope="row">
											<button
												type="button"
												className="link"
												onClick={() => {
													setMonth(m.month);
													setPeriod("month");
												}}
											>
												{monthWords(m.month).split(" ")[0]}
											</button>
										</th>
										<td className="money">
											{money(m.income_sen)}
											<div className="bar" aria-hidden="true">
												<div
													style={{ width: `${(m.income_sen / most) * 100}%` }}
												/>
											</div>
										</td>
										<td className="money">
											{money(m.spent_sen)}
											<div className="bar dim" aria-hidden="true">
												<div
													style={{
														width: `${(Math.max(m.spent_sen, 0) / most) * 100}%`,
													}}
												/>
											</div>
										</td>
										<td className="money">
											{money(m.income_sen - m.spent_sen)}
										</td>
									</tr>
								))}
						</tbody>
					</table>
				</>
			) : null}
			<Problem text={list.error} />
			{list.data ? (
				<section>
					<p className="summary">
						{list.data.count} {list.data.count === 1 ? "entry" : "entries"} ·
						Income {money(list.data.income_sen)} · Spending{" "}
						{money(list.data.spent_sen)}
					</p>
					<EntryRows
						entries={list.data.entries}
						setup={setup}
						onOpen={onOpen}
					/>
					{list.data.count > list.data.entries.length ? (
						limit < 500 ? (
							<button
								type="button"
								onClick={() => setLimit(Math.min(limit + 100, 500))}
							>
								Show more
							</button>
						) : (
							<p>Showing the newest 500. Use the filters to narrow the list.</p>
						)
					) : null}
				</section>
			) : null}
		</>
	);
}

function StatementLines({
	title,
	lines,
	total,
}: {
	title: string;
	lines: Line[];
	total: number;
}) {
	return (
		<table>
			<caption>
				<h2>{title}</h2>
			</caption>
			<tbody>
				{lines.map((line) => (
					<tr key={line.name}>
						<th scope="row">{line.name}</th>
						<td className="money">{money(line.sen)}</td>
					</tr>
				))}
				<tr className="total">
					<th scope="row">Total {title.toLowerCase()}</th>
					<td className="money">{money(total)}</td>
				</tr>
			</tbody>
		</table>
	);
}

export function Statements({ setup, stamp }: ScreenProps) {
	const now = setup.today.slice(0, 7);
	const [month, setMonth] = useState(now);
	const { data, error } = useLoad<StatementData>(
		`statement?month=${month}`,
		stamp,
	);
	const reasons: Line[] = data
		? [
				{ name: "Net for the month", sen: data.net_sen },
				{ name: "Starting balances of new accounts", sen: data.opening_sen },
				{ name: "Balance adjustments", sen: data.adjustment_sen },
				{
					name: "Refunds that belong to another month",
					sen: data.refund_timing_sen,
				},
			].filter((line, i) => i === 0 || line.sen)
		: [];
	return (
		<>
			<h1>Monthly statement</h1>
			<MonthPicker month={month} onChange={setMonth} last={now} />
			<Problem text={error} />
			{data ? (
				<div className="statement">
					{data.month === now ? (
						<p className="summary">
							This month so far. It changes as you add entries.
						</p>
					) : null}
					<section className="card totals">
						<div>
							<h2>Net</h2>
							<p className="money biggest">{money(data.net_sen)}</p>
						</div>
						<div>
							<h2>Income</h2>
							<p className="money big">{money(data.income_sen)}</p>
						</div>
						<div>
							<h2>Spending</h2>
							<p className="money big">{money(data.spent_sen)}</p>
						</div>
					</section>
					<p className="summary">
						Net is income minus spending. Transfers between your accounts are
						not counted.
					</p>
					<div className="columns">
						<StatementLines
							title="Income"
							lines={data.income}
							total={data.income_sen}
						/>
						<StatementLines
							title="Spending"
							lines={data.spending}
							total={data.spent_sen}
						/>
					</div>
					{data.accounts.length ? (
						<>
							<table>
								<caption>
									<h2>Accounts</h2>
								</caption>
								<thead>
									<tr>
										<th scope="col">Account</th>
										<th scope="col">Start</th>
										<th scope="col">{data.month === now ? "Now" : "End"}</th>
										<th scope="col">Change</th>
									</tr>
								</thead>
								<tbody>
									{data.accounts.map((a) => (
										<tr key={a.id}>
											<th scope="row">{a.name}</th>
											<td className="money">{money(a.start_sen)}</td>
											<td className="money">{money(a.end_sen)}</td>
											<td className="money">
												{money(a.end_sen - a.start_sen)}
											</td>
										</tr>
									))}
								</tbody>
							</table>
							<table>
								<caption>
									<h2>Why the total changed</h2>
								</caption>
								<tbody>
									{reasons.map((line) => (
										<tr key={line.name}>
											<th scope="row">{line.name}</th>
											<td className="money">{money(line.sen)}</td>
										</tr>
									))}
									<tr className="total">
										<th scope="row">Change in all accounts</th>
										<td className="money">{money(data.change_sen)}</td>
									</tr>
								</tbody>
							</table>
							<p className="summary">
								Money you owe is shown as a minus amount.
							</p>
						</>
					) : null}
					<button type="button" onClick={() => window.print()}>
						Print or save as PDF
					</button>
				</div>
			) : null}
		</>
	);
}

function LimitForm({
	row,
	month,
	onClose,
	onSaved,
}: {
	row: BudgetRow;
	month: string;
	onClose: () => void;
	onSaved: (m: string) => void;
}) {
	const [limit, setLimit] = useState(row.limit_sen ? plain(row.limit_sen) : "");
	const { busy, error, setError, run } = useSave();
	const save = (sen: number | null) =>
		run(async () => {
			await send("PUT", `budgets/${row.id}`, { month, limit_sen: sen });
			onSaved(sen ? "Budget saved" : "Limit removed");
		});
	return (
		<Dialog title={`${row.name} budget`} onClose={onClose}>
			<form
				onSubmit={(e: Submit) => {
					e.preventDefault();
					const sen = parseSen(limit);
					if (!sen || sen < 0) return setError("Enter an amount above zero.");
					save(sen);
				}}
			>
				<Field
					label="Monthly limit"
					hint={`Applies from ${monthWords(month)} until you change it. Earlier months stay as they are.`}
				>
					<AmountInput value={limit} onChange={setLimit} />
				</Field>
				<Problem text={error} />
				<div className="actions">
					<button type="submit" className="main" disabled={busy}>
						Save
					</button>
					{row.limit_sen ? (
						<button type="button" disabled={busy} onClick={() => save(null)}>
							Remove limit
						</button>
					) : null}
				</div>
			</form>
		</Dialog>
	);
}

export function Budgets({ setup, stamp, onSaved }: ScreenProps) {
	const now = setup.today.slice(0, 7);
	const [month, setMonth] = useState(now);
	const [editing, setEditing] = useState<BudgetRow | null>(null);
	const { data, error } = useLoad<BudgetRow[]>(`budgets?month=${month}`, stamp);
	const limited = data?.filter((b) => b.limit_sen) ?? [];
	const rest = data?.filter((b) => !b.limit_sen) ?? [];
	const total = (rows: BudgetRow[], key: "limit_sen" | "spent_sen") =>
		rows.reduce((t, r) => t + (r[key] ?? 0), 0);
	return (
		<>
			<h1>Budgets</h1>
			<MonthPicker month={month} onChange={setMonth} last={now} />
			<Problem text={error} />
			{limited.length ? (
				<p className="summary">
					Spent {money(total(limited, "spent_sen"))} of{" "}
					{money(total(limited, "limit_sen"))} in categories with a limit
				</p>
			) : null}
			<ul className="rows">
				{limited.map((b) => (
					<li key={b.id}>
						<BudgetBar row={b} />
						<button
							type="button"
							aria-label={`Change limit for ${b.name}`}
							onClick={() => setEditing(b)}
						>
							Change
						</button>
					</li>
				))}
			</ul>
			{rest.length ? <h2>Without a limit</h2> : null}
			<ul className="rows">
				{rest.map((b) => (
					<li key={b.id}>
						<span>{b.name}</span>
						<span className="money">{money(b.spent_sen)} spent</span>
						<button
							type="button"
							aria-label={`Set limit for ${b.name}`}
							onClick={() => setEditing(b)}
						>
							Set limit
						</button>
					</li>
				))}
			</ul>
			{editing ? (
				<LimitForm
					row={editing}
					month={month}
					onClose={() => setEditing(null)}
					onSaved={(m) => {
						setEditing(null);
						onSaved(m);
					}}
				/>
			) : null}
		</>
	);
}

export function Accounts({
	setup,
	stamp,
	onSaved,
	onOpen,
	chosen,
}: ScreenProps & { chosen: number | null }) {
	const [dialog, setDialog] = useState<"" | "add" | "edit" | "match">("");
	const { error, setError, run } = useSave();
	const account = setup.accounts.find((a) => a.id === chosen);
	const list = useLoad<EntryList>(
		`entries?limit=100${account ? `&account=${account.id}` : ""}`,
		stamp,
	);
	const done = (m: string) => {
		setDialog("");
		setError("");
		onSaved(m);
	};
	const archive = (a: Account) =>
		run(async () => {
			await send("PUT", `accounts/${a.id}`, {
				name: a.name,
				archived: !a.archived,
			});
			done(a.archived ? "Account reopened" : "Account closed");
		});
	const forms = (
		<>
			{dialog === "add" || (dialog === "edit" && account) ? (
				<AccountForm
					setup={setup}
					account={dialog === "edit" ? account : undefined}
					onClose={() => setDialog("")}
					onSaved={done}
				/>
			) : null}
			{dialog === "match" && account ? (
				<BalanceForm
					account={account}
					onClose={() => setDialog("")}
					onSaved={done}
				/>
			) : null}
		</>
	);
	if (account)
		return (
			<>
				<p>
					<a href="#accounts">All accounts</a>
				</p>
				<h1>{account.name}</h1>
				<p>
					{TYPES[account.type]}
					{account.archived ? " · Closed" : ""}
				</p>
				<p className="money biggest">
					{owes(account.type) ? (
						<>
							<Owed sen={account.balance_sen} />
							{account.balance_sen > 0 ? null : <small> owed</small>}
						</>
					) : (
						money(account.balance_sen)
					)}
				</p>
				<div className="actions">
					<button type="button" onClick={() => setDialog("match")}>
						Match real balance
					</button>
					<button type="button" onClick={() => setDialog("edit")}>
						Edit
					</button>
					<button type="button" onClick={() => archive(account)}>
						{account.archived ? "Reopen account" : "Close account"}
					</button>
				</div>
				<Problem text={error || list.error} />
				<h2>Entries</h2>
				{list.data ? (
					<EntryRows
						entries={list.data.entries}
						setup={setup}
						onOpen={onOpen}
					/>
				) : null}
				{list.data && list.data.count > 100 ? (
					<p>
						These are the newest 100. See the rest in{" "}
						<a href="#history">History</a>.
					</p>
				) : null}
				{forms}
			</>
		);
	const rows = (closed: boolean) => (
		<ul className="rows">
			{setup.accounts
				.filter((a) => Boolean(a.archived) === closed)
				.map((a) => (
					<li key={a.id}>
						<span>
							<a href={`#accounts/${a.id}`}>{a.name}</a>
							<small>{TYPES[a.type]}</small>
						</span>
						<span className="money">
							{owes(a.type) ? (
								<Owed sen={a.balance_sen} />
							) : (
								money(a.balance_sen)
							)}
							{owes(a.type) && a.balance_sen <= 0 ? <small> owed</small> : null}
						</span>
					</li>
				))}
		</ul>
	);
	return (
		<>
			<h1>Accounts</h1>
			{rows(false)}
			<button type="button" onClick={() => setDialog("add")}>
				Add account
			</button>
			{setup.accounts.some((a) => a.archived) ? (
				<>
					<h2>Closed</h2>
					{rows(true)}
				</>
			) : null}
			{forms}
		</>
	);
}

function Categories({
	setup,
	onSaved,
}: {
	setup: Setup;
	onSaved: (m: string) => void;
}) {
	const [editing, setEditing] = useState<
		Category | "expense" | "income" | null
	>(null);
	const [name, setName] = useState("");
	const { busy, error, run } = useSave();
	const change = (c: Category, next: { name?: string; archived?: boolean }) =>
		run(async () => {
			await send("PUT", `categories/${c.id}`, {
				name: c.name,
				archived: Boolean(c.archived),
				...next,
			});
			setEditing(null);
			onSaved("Saved");
		});
	const save = (e: Submit) => {
		e.preventDefault();
		if (editing && typeof editing !== "string") change(editing, { name });
		else
			run(async () => {
				await send("POST", "categories", { name, kind: editing });
				setEditing(null);
				onSaved("Category added");
			});
	};
	const open = (target: Category | "expense" | "income") => {
		setName(typeof target === "string" ? "" : target.name);
		setEditing(target);
	};
	return (
		<section>
			<h2>Categories</h2>
			{editing ? null : <Problem text={error} />}
			<div className="columns">
				{(["expense", "income"] as const).map((kind) => (
					<div key={kind}>
						<h3>{kind === "expense" ? "Spending" : "Income"}</h3>
						<ul className="rows tight">
							{setup.categories
								.filter((c) => c.kind === kind)
								.map((c) => (
									<li key={c.id}>
										<span>
											{c.name}
											{c.archived ? <small>Hidden</small> : null}
										</span>
										<span className="pair">
											<button
												type="button"
												className="quiet"
												aria-label={`Rename ${c.name}`}
												onClick={() => open(c)}
											>
												Rename
											</button>
											<button
												type="button"
												className="quiet"
												aria-label={`${c.archived ? "Show" : "Hide"} ${c.name}`}
												onClick={() => change(c, { archived: !c.archived })}
											>
												{c.archived ? "Show" : "Hide"}
											</button>
										</span>
									</li>
								))}
						</ul>
						<button type="button" onClick={() => open(kind)}>
							Add {kind === "expense" ? "spending" : "income"} category
						</button>
					</div>
				))}
			</div>
			{editing ? (
				<Dialog
					title={
						typeof editing === "string" ? "Add category" : "Rename category"
					}
					onClose={() => setEditing(null)}
				>
					<form onSubmit={save}>
						<Field label="Name">
							<input
								required
								maxLength={60}
								value={name}
								onChange={(e: Change) => setName(e.target.value)}
							/>
						</Field>
						<Problem text={error} />
						<button type="submit" className="main" disabled={busy}>
							Save
						</button>
					</form>
				</Dialog>
			) : null}
		</section>
	);
}

type SavePicker = (options: { suggestedName: string }) => Promise<{
	createWritable(): Promise<{
		write(data: Blob): Promise<void>;
		close(): Promise<void>;
	}>;
}>;

function Backup({
	today,
	onSaved,
}: {
	today: string;
	onSaved: (m: string) => void;
}) {
	const [first, setFirst] = useState("");
	const [second, setSecond] = useState("");
	const { busy, error, setError, run } = useSave();
	const save = (e: Submit) => {
		e.preventDefault();
		if (first !== second) return setError("The two passphrases are different.");
		run(async () => {
			const name = `finance-backup-${today}.db`;
			const picker = (window as { showSaveFilePicker?: SavePicker })
				.showSaveFilePicker;
			let place = null;
			if (picker)
				try {
					place = await picker.call(window, { suggestedName: name });
				} catch (e) {
					if ((e as Error).name === "AbortError") return; // the person cancelled
					throw e;
				}
			const data = await (
				await send("POST", "backup", { passphrase: first })
			).blob();
			if (place) {
				const file = await place.createWritable();
				await file.write(data);
				await file.close();
			} else {
				const link = document.createElement("a");
				link.href = URL.createObjectURL(data);
				link.download = name;
				link.click();
				setTimeout(() => URL.revokeObjectURL(link.href), 60_000);
			}
			setFirst("");
			setSecond("");
			onSaved(place ? "Backup saved" : "Backup sent to your Downloads folder");
		});
	};
	return (
		<section>
			<h2>Back up</h2>
			<p>
				Saves an encrypted copy of everything. Keep it somewhere other than this
				PC, and keep the passphrase safe. Without the passphrase, nobody can
				open the backup, including you.
			</p>
			<form onSubmit={save}>
				<Field label="Passphrase" hint="At least 12 characters.">
					<input
						type="password"
						autoComplete="new-password"
						required
						minLength={12}
						value={first}
						onChange={(e: Change) => setFirst(e.target.value)}
					/>
				</Field>
				<Field label="Passphrase again">
					<input
						type="password"
						autoComplete="new-password"
						required
						value={second}
						onChange={(e: Change) => setSecond(e.target.value)}
					/>
				</Field>
				<Problem text={error} />
				<button type="submit" disabled={busy}>
					Save backup
				</button>
			</form>
		</section>
	);
}

function Restore({ onSaved }: { onSaved: (m: string) => void }) {
	const [file, setFile] = useState<File | null>(null);
	const [passphrase, setPassphrase] = useState("");
	const [sure, setSure] = useState(false);
	const { busy, error, run } = useSave();
	const save = (e: Submit) => {
		e.preventDefault();
		run(async () => {
			const secret = new TextEncoder().encode(passphrase);
			const length = new DataView(new ArrayBuffer(4));
			length.setUint32(0, secret.length);
			await send(
				"POST",
				"restore",
				new Blob([length.buffer, secret, file as File]),
			);
			setPassphrase("");
			setSure(false);
			onSaved("Backup restored");
		});
	};
	return (
		<section>
			<h2>Restore</h2>
			<p>
				Replaces everything in the app with a backup. The backup is checked
				first, and nothing changes if it fails.
			</p>
			<form onSubmit={save}>
				<Field label="Backup file">
					<input
						type="file"
						required
						onChange={(e: Change) => setFile(e.target.files?.[0] ?? null)}
					/>
				</Field>
				<Field label="Its passphrase">
					<input
						type="password"
						autoComplete="off"
						required
						value={passphrase}
						onChange={(e: Change) => setPassphrase(e.target.value)}
					/>
				</Field>
				<label className="check">
					<input
						type="checkbox"
						required
						checked={sure}
						onChange={(e: Change) => setSure(e.target.checked)}
					/>
					Replace my current records
				</label>
				<Problem text={error} />
				<button type="submit" disabled={busy}>
					Restore backup
				</button>
			</form>
		</section>
	);
}

function Erase({ onSaved }: { onSaved: (m: string) => void }) {
	const [word, setWord] = useState("");
	const { busy, error, run } = useSave();
	return (
		<section>
			<h2>Erase everything</h2>
			<p>
				Deletes every account, entry, budget and category change on this PC.
				This cannot be undone. Backup files you saved elsewhere are not touched.
			</p>
			<form
				onSubmit={(e: Submit) => {
					e.preventDefault();
					run(async () => {
						await send("POST", "erase", { confirm: word });
						setWord("");
						onSaved("Everything was erased");
					});
				}}
			>
				<Field label="Type ERASE to confirm">
					<input
						autoComplete="off"
						value={word}
						onChange={(e: Change) => setWord(e.target.value)}
					/>
				</Field>
				<Problem text={error} />
				<button
					type="submit"
					className="danger"
					disabled={busy || word !== "ERASE"}
				>
					Erase everything
				</button>
			</form>
		</section>
	);
}

export function Settings({ setup, onSaved }: ScreenProps) {
	return (
		<>
			<h1>Settings</h1>
			<Categories setup={setup} onSaved={onSaved} />
			<Backup today={setup.today} onSaved={onSaved} />
			<Restore onSaved={onSaved} />
			<Erase onSaved={onSaved} />
		</>
	);
}
