import { type ReactNode, useState } from "react";
import {
	type Account,
	type BudgetRow,
	type EntryList,
	type Line,
	owes,
	type PlansData,
	type StatementData,
	type Trends,
	useLoad,
} from "./api";
import { BridgeChart, DayGrid, MoneyFlow, Ring, TrendChart } from "./charts";
import { AccountForm } from "./forms";
import { money, monthWords } from "./money";
import { EntryRows, Figure, Problem, shade } from "./parts";
import { billsLeft, DueRows, GoalBar } from "./plans";
import { BudgetBar, HAVE, Owed, type ScreenProps, sum } from "./screens";

function Fact({
	label,
	sen,
	children,
	tone,
}: {
	label: string;
	sen: number;
	children?: ReactNode;
	tone?: string;
}) {
	return (
		<div className="fact">
			<h2>{label}</h2>
			<p className={`money ${tone ?? ""}`}>{money(sen)}</p>
			{children ? <small>{children}</small> : null}
		</div>
	);
}

function AccountCards({
	accounts,
	trends,
}: {
	accounts: Account[];
	trends: Trends | null;
}) {
	const [shown, setShown] = useState(accounts[0]?.id ?? 0);
	return (
		<ul className="cards">
			{accounts.map((a) => {
				const line = trends?.balances[a.id] ?? [];
				const low = Math.min(...line);
				const span = Math.max(...line) - low || 1;
				const open = a.id === shown;
				return (
					<li key={a.id} className={`${shade(a.type)} ${open ? "open" : ""}`}>
						<button
							type="button"
							aria-expanded={open}
							onClick={() => setShown(a.id)}
						>
							<span>{a.name}</span>
							<span className="money">{money(a.balance_sen)}</span>
						</button>
						<div className="inside" hidden={!open}>
							{line.length > 1 ? (
								<svg
									role="img"
									aria-label={`Balance of ${a.name} since ${monthWords(trends?.first.slice(0, 7) ?? "")}`}
									viewBox="0 0 100 40"
									preserveAspectRatio="none"
								>
									<path
										d={line
											.map(
												(v, i) =>
													`${i ? "L" : "M"}${((i / (line.length - 1)) * 100).toFixed(2)} ${(37 - ((v - low) / span) * 34).toFixed(2)}`,
											)
											.join("")}
									/>
								</svg>
							) : null}
							{a.balance_sen < 0 ? (
								<p>Below zero. An entry may be missing.</p>
							) : null}
							<a href={`#accounts/${a.id}`}>Open {a.name}</a>
						</div>
					</li>
				);
			})}
		</ul>
	);
}

/** Plain facts worked out from the entries, most useful first. */
function facts(statement: StatementData, budgets: BudgetRow[]): string[] {
	const found: string[] = [];
	const over = budgets.filter((b) => b.limit_sen && b.spent_sen > b.limit_sen);
	if (over.length)
		found.push(
			`${over.map((b) => b.name).join(", ")} ${over.length === 1 ? "is" : "are"} over the limit you set.`,
		);
	const [top] = statement.spending;
	if (top && top.sen > 0 && statement.spent_sen > top.sen)
		found.push(
			`${top.name} takes ${Math.round((top.sen / statement.spent_sen) * 100)}% of your spending. Everything else came to ${money(statement.spent_sen - top.sen)}.`,
		);
	if (statement.net_sen < 0)
		found.push(
			`You have spent ${money(-statement.net_sen)} more than you earned this month.`,
		);
	return found;
}

export function Home({
	setup,
	stamp,
	onSaved,
	onOpen,
	onRecord,
	top,
}: ScreenProps & { top: ReactNode }) {
	const [adding, setAdding] = useState(false);
	const [view, setView] = useState<"flow" | "bridge">("flow");
	const month = setup.today.slice(0, 7);
	const statement = useLoad<StatementData>(`statement?month=${month}`, stamp);
	const budgets = useLoad<BudgetRow[]>(`budgets?month=${month}`, stamp);
	const trends = useLoad<Trends>("trends", stamp);
	const recent = useLoad<EntryList>("entries?limit=5", stamp);
	const planned = useLoad<PlansData>("plans", stamp);
	const open = setup.accounts.filter((a) => !a.archived);
	if (!open.length)
		return (
			<div className="primary">
				{top}
				<section className="empty glass">
					<h2>Start with one account</h2>
					<p>Add a bank account, e-wallet or cash, with what is in it now.</p>
					<button
						type="button"
						className="main"
						onClick={() => setAdding(true)}
					>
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
			</div>
		);
	const all = setup.accounts;
	const worth = all.reduce((t, a) => t + a.balance_sen, 0);
	const have = open.filter((a) => HAVE.includes(a.type));
	const limited = budgets.data?.filter((b) => b.limit_sen) ?? [];
	const left = limited.reduce(
		(t, b) => t + (b.limit_sen ?? 0) - b.spent_sen,
		0,
	);
	const s = statement.data;
	const owned: Line[] = (
		[
			["bank", "Bank"],
			["savings", "Savings"],
			["ewallet", "E-wallet"],
			["cash", "Cash"],
		] as const
	)
		.map(([type, name]) => ({ name, sen: sum(open, [type]) }))
		.filter((line) => line.sen > 0);
	const line = trends.data
		? Object.values(trends.data.balances).reduce<number[]>(
				(total, one) => one.map((v, i) => v + (total[i] ?? 0)),
				[],
			)
		: [];
	const bills = planned.data ? billsLeft(planned.data, setup) : 0;
	const goals = planned.data?.goals.filter((g) => !g.finished_on) ?? [];
	const debts = open.filter((a) => owes(a.type));
	const notes = s && budgets.data ? facts(s, budgets.data) : [];
	return (
		<div className="home">
			<div className="primary">
				{top}
				<Problem
					text={
						statement.error ||
						budgets.error ||
						trends.error ||
						recent.error ||
						planned.error
					}
				/>
				<div className="hero">
					<div>
						<h2 className="label">Net worth</h2>
						<p className="money biggest">
							<Figure sen={worth} />
						</p>
						{s ? (
							<p className={s.change_sen < 0 ? "minus" : "plus"}>
								{s.change_sen === 0
									? "No change this month"
									: `${s.change_sen < 0 ? "Down" : "Up"} ${money(Math.abs(s.change_sen))} in ${monthWords(month).split(" ")[0]}`}
							</p>
						) : null}
						<div className="facts">
							<Fact label="Can spend now" sen={sum(open, HAVE)}>
								{bills
									? `${money(sum(open, HAVE) - bills)} after bills due this month`
									: "Bank, e-wallet, cash"}
							</Fact>
							{limited.length ? (
								<div className="fact">
									<h2>Budgets</h2>
									<p className={`money ${left < 0 ? "minus" : ""}`}>
										{money(Math.abs(left))}
									</p>
									<small>
										{left < 0 ? "over in total" : "left in total"} this month
									</small>
								</div>
							) : null}
							<Fact label="Income" sen={s?.income_sen ?? 0} tone="plus" />
							<Fact label="Spending" sen={s?.spent_sen ?? 0} tone="minus" />
						</div>
					</div>
					{trends.data && line.length > 1 ? (
						<TrendChart
							name="Net worth"
							first={trends.data.first}
							line={line}
						/>
					) : null}
				</div>
				<section className="glass">
					<header>
						{/* biome-ignore lint/a11y/useSemanticElements: these buttons are not form fields */}
						<div className="tabs" role="group" aria-label="Chart">
							<button
								type="button"
								aria-pressed={view === "flow"}
								onClick={() => setView("flow")}
							>
								Money flow
							</button>
							<button
								type="button"
								aria-pressed={view === "bridge"}
								onClick={() => setView("bridge")}
							>
								Net worth change
							</button>
						</div>
					</header>
					{s ? (
						view === "flow" ? (
							<MoneyFlow
								statement={s}
								budgets={budgets.data ?? []}
								categories={setup.categories}
							/>
						) : (
							<BridgeChart statement={s} worth={worth} />
						)
					) : null}
				</section>
				<div className="columns">
					<section>
						<div className="heading">
							<h2>Budgets</h2>
							{limited.length ? (
								<small className="tick-key">Today's point in the month</small>
							) : null}
						</div>
						{limited.map((b) => (
							<BudgetBar key={b.id} row={b} today={setup.today} />
						))}
						{budgets.data && !limited.length ? (
							<p>
								No limits yet. <a href="#budgets">Set a budget</a>
							</p>
						) : null}
					</section>
					{trends.data ? (
						<DayGrid today={setup.today} spent={trends.data.spent} />
					) : null}
				</div>
				{planned.data ? (
					<div className="columns later">
						<section>
							<div className="heading">
								<h2>Coming up</h2>
								<a href="#plans">See all</a>
							</div>
							{planned.data.due.length ? (
								<DueRows
									data={planned.data}
									due={planned.data.due.slice(0, 4)}
									setup={setup}
									onRecord={onRecord}
								/>
							) : (
								<p>
									Nothing planned. <a href="#plans">Add a bill or payday</a>
								</p>
							)}
						</section>
						<section>
							<div className="heading">
								<h2>Savings goals</h2>
								<a href="#plans">See all</a>
							</div>
							{goals.slice(0, 3).map((g) => (
								<GoalBar key={g.goal_id} goal={g} />
							))}
							{goals.length ? null : (
								<p>
									No goals yet. <a href="#plans">Add a goal</a>
								</p>
							)}
						</section>
					</div>
				) : null}
			</div>
			<section className="side" aria-label="Accounts and latest entries">
				<div className="heading">
					<h2>Accounts</h2>
					<a href="#accounts">See all</a>
				</div>
				{have.length ? (
					<AccountCards accounts={have} trends={trends.data} />
				) : null}
				<h2>What you own and owe</h2>
				{owned.length ? <Ring lines={owned} /> : null}
				<dl className="sheet">
					<dt>Owned</dt>
					<dd className="money">{money(sum(open, [...HAVE, "savings"]))}</dd>
					{debts.map((a) => (
						<div key={a.id}>
							<dt>{a.name}, owed</dt>
							<dd className="money">
								<Owed sen={a.balance_sen} />
							</dd>
						</div>
					))}
				</dl>
				{open.some((a) => a.type === "savings") ? (
					<small>Savings are counted at what you put in.</small>
				) : null}
				<div className="heading">
					<h2>Latest</h2>
					<a href="#history">See all</a>
				</div>
				{recent.data?.entries.length ? (
					<EntryRows
						entries={recent.data.entries}
						setup={setup}
						onOpen={onOpen}
					/>
				) : null}
				{notes.length ? (
					<>
						<h2>Worth a look</h2>
						{notes.slice(0, 2).map((note) => (
							<p key={note}>{note}</p>
						))}
					</>
				) : null}
			</section>
		</div>
	);
}
