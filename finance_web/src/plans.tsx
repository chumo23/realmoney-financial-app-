import { useState } from "react";
import {
	type Due,
	type Entry,
	type Goal,
	type Plan,
	type PlansData,
	type Setup,
	send,
	useLoad,
	useSave,
} from "./api";
import { DueStrip } from "./charts";
import {
	AccountTiles,
	BAD_AMOUNT,
	CategorySelect,
	CategoryTiles,
	type FormProps,
	text,
	usualFee,
} from "./forms";
import { dateWords, money, parseSen, plain, shiftMonth } from "./money";
import {
	AmountInput,
	categoryIcon,
	DateInput,
	Dialog,
	Field,
	Icon,
	names,
	Problem,
} from "./parts";
import { HAVE, type ScreenProps } from "./screens";

type Change = { target: HTMLInputElement & HTMLSelectElement };
type Submit = { preventDefault: () => void };

/** How often, as the choices in the form: a unit and how many of it. */
const REPEATS: Record<string, string> = {
	"month 1": "Every month",
	"week 1": "Every week",
	"week 2": "Every 2 weeks",
	"month 3": "Every 3 months",
	"month 6": "Every 6 months",
	"year 1": "Every year",
	"once 1": "Once",
};

const dayNumber = (date: string) =>
	Date.parse(`${date}T00:00:00Z`) / 86_400_000;

/** How far away a due date is, in words. */
export function away(date: string, today: string): string {
	const days = dayNumber(date) - dayNumber(today);
	if (days === 0) return "Today";
	if (days === 1) return "Tomorrow";
	if (days === -1) return "1 day late";
	return days < 0 ? `${-days} days late` : `In ${days} days`;
}

/** What still has to leave spendable accounts by the end of this month, late payments included. */
export function billsLeft(data: PlansData, setup: Setup): number {
	const spendable = (id: number | null) =>
		HAVE.includes(setup.accounts.find((a) => a.id === id)?.type ?? "");
	return data.due
		.filter((d) => d.due.slice(0, 7) <= setup.today.slice(0, 7))
		.map((d) => data.plans.find((p) => p.plan_id === d.plan_id))
		.reduce(
			(total, p) =>
				p &&
				p.kind !== "income" &&
				spendable(p.account_id) &&
				!spendable(p.to_account_id)
					? total + p.amount_sen
					: total,
			0,
		);
}

const signed = (plan: Plan) =>
	`${plan.kind === "income" ? "+ " : plan.kind === "expense" ? "− " : ""}${money(plan.amount_sen)}`;

const place = (plan: Plan, setup: Setup) => {
	const { account } = names(setup);
	return plan.to_account_id
		? `${account(plan.account_id)} to ${account(plan.to_account_id)}`
		: account(plan.account_id);
};

const planIcon = (plan: Plan, setup: Setup) =>
	plan.kind === "transfer"
		? "swap"
		: categoryIcon(
				names(setup).category(plan.category_id),
				plan.kind === "income",
			);

export function DueRows({
	data,
	due,
	setup,
	onRecord,
	onSkip,
}: {
	data: PlansData;
	due: Due[];
	setup: Setup;
	onRecord: (plan: Plan, due: string) => void;
	onSkip?: (due: Due) => void;
}) {
	return (
		<ul className="dues">
			{due.map((d) => {
				const plan = data.plans.find((p) => p.plan_id === d.plan_id);
				if (!plan) return null;
				const label = `${plan.name}, ${dateWords(d.due)}`;
				return (
					<li key={`${d.plan_id} ${d.due}`} className={plan.kind}>
						<Icon name={planIcon(plan, setup)} />
						<span className="what">
							<strong>{plan.name}</strong>
							<small>
								<span className={d.due < setup.today ? "late" : ""}>
									{away(d.due, setup.today)}
								</span>
								{` · ${dateWords(d.due).slice(0, -5)} · ${place(plan, setup)}`}
							</small>
						</span>
						<span className="money">{signed(plan)}</span>
						<button
							type="button"
							aria-label={`Record ${label}`}
							onClick={() => onRecord(plan, d.due)}
						>
							Record
						</button>
						{onSkip ? (
							<button
								type="button"
								className="quiet"
								aria-label={`Skip ${label}`}
								onClick={() => onSkip(d)}
							>
								Skip
							</button>
						) : null}
					</li>
				);
			})}
		</ul>
	);
}

const pace = (goal: Goal) => {
	if (goal.finished_on) return `Finished on ${dateWords(goal.finished_on)}`;
	if (goal.saved_sen >= goal.target_sen) return "Reached";
	const by = goal.by_date ? dateWords(goal.by_date) : "";
	if (goal.monthly_sen)
		return `${money(goal.monthly_sen)} a month to reach it by ${by}`;
	return by
		? `${by} has passed, ${money(goal.target_sen - goal.saved_sen)} to go`
		: `${money(goal.target_sen - goal.saved_sen)} to go`;
};

export function GoalBar({ goal }: { goal: Goal }) {
	const share = goal.finished_on ? 1 : goal.saved_sen / goal.target_sen;
	return (
		<div className={`budget goal ${share >= 1 ? "reached" : ""}`}>
			<span>{goal.name}</span>
			<span className="money">{Math.floor(share * 100)}%</span>
			<div className="bar" aria-hidden="true">
				<div style={{ width: `${share * 100}%` }} />
			</div>
			<small>
				{goal.finished_on
					? money(goal.target_sen)
					: `${money(goal.saved_sen)} of ${money(goal.target_sen)}`}
			</small>
			<small>{pace(goal)}</small>
		</div>
	);
}

/** The same day next month, or its last day if that month is shorter. */
function monthLater(date: string): string {
	const month = shiftMonth(date.slice(0, 7), 1);
	const [y, m] = month.split("-").map(Number);
	const last = new Date(Date.UTC(y, m, 0)).getUTCDate();
	return `${month}-${String(Math.min(Number(date.slice(8)), last)).padStart(2, "0")}`;
}

/** Add or change a planned payment. `from` starts it as a copy of a recorded entry. */
export function PlanForm({
	setup,
	onClose,
	onSaved,
	plan,
	from: entry,
}: FormProps & { plan?: Plan; from?: Entry }) {
	const start = plan ?? entry;
	const [id] = useState(() => plan?.plan_id ?? crypto.randomUUID());
	const [name, setName] = useState(
		plan?.name ??
			(entry
				? (entry.note || names(setup).category(entry.category_id)).slice(0, 60)
				: ""),
	);
	const [kind, setKind] = useState<string>(start?.kind ?? "expense");
	const [amount, setAmount] = useState(start ? plain(start.amount_sen) : "");
	const [account, setAccount] = useState(text(start?.account_id));
	const [to, setTo] = useState(text(start?.to_account_id));
	const [category, setCategory] = useState(text(start?.category_id));
	const [fee, setFee] = useState(start?.fee_sen ? plain(start.fee_sen) : "");
	const [repeat, setRepeat] = useState(
		plan ? `${plan.unit} ${plan.step}` : "month 1",
	);
	const [next, setNext] = useState(
		plan?.next ?? (entry ? monthLater(entry.date) : ""),
	);
	const [last, setLast] = useState(plan?.last ?? "");
	const [asking, setAsking] = useState(false);
	const { busy, error, setError, run } = useSave();
	const transfer = kind === "transfer";
	const target = setup.accounts.find((a) => String(a.id) === to);
	const hasFee = transfer && fee.trim() !== "";
	const feeCategory = category || usualFee(setup, target);
	const save = (e: Submit) => {
		e.preventDefault();
		const sen = parseSen(amount);
		const feeSen = hasFee ? parseSen(fee) : 0;
		if (sen === null || feeSen === null) return setError(BAD_AMOUNT);
		const [unit, step] = repeat.split(" ");
		run(async () => {
			await send("PUT", `plans/${id}?version=${plan?.version ?? 0}`, {
				name,
				kind,
				amount_sen: sen,
				account_id: Number(account),
				to_account_id: transfer ? Number(to) : null,
				category_id: transfer
					? hasFee
						? Number(feeCategory)
						: null
					: Number(category),
				fee_sen: feeSen,
				unit,
				step: Number(step),
				next,
				last: last || null,
			});
			onSaved(plan ? "Saved" : `${name} planned`);
		});
	};
	return (
		<Dialog
			title={plan ? "Edit planned payment" : "Plan a payment"}
			onClose={onClose}
			medium
		>
			<form onSubmit={save} className="plan-form">
				<Field label="Name">
					<input
						required
						maxLength={60}
						placeholder="Room rent"
						value={name}
						onChange={(e: Change) => setName(e.target.value)}
					/>
				</Field>
				<fieldset className="choice">
					<legend>Type</legend>
					{(["expense", "income", "transfer"] as const).map((k) => (
						<label key={k}>
							<input
								type="radio"
								name="plan-kind"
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
				<div className="pair-fields">
					<Field
						label="Usual amount"
						hint="You can change it each time you record it."
					>
						<AmountInput value={amount} onChange={setAmount} />
					</Field>
					<Field label="Repeats">
						<select
							value={repeat}
							onChange={(e: Change) => setRepeat(e.target.value)}
						>
							{Object.entries(REPEATS).map(([key, label]) => (
								<option key={key} value={key}>
									{label}
								</option>
							))}
						</select>
					</Field>
					<Field label={repeat === "once 1" ? "Due date" : "Next due date"}>
						<DateInput
							value={next}
							onChange={setNext}
							today={setup.today}
							future
						/>
					</Field>
					{repeat === "once 1" ? null : (
						<Field label="Ends on (optional)">
							<DateInput
								value={last}
								onChange={setLast}
								today={setup.today}
								future
								required={false}
							/>
						</Field>
					)}
				</div>
				{transfer ? null : (
					<CategoryTiles
						setup={setup}
						kind={kind === "income" ? "income" : "expense"}
						value={category}
						onChange={setCategory}
					/>
				)}
				<AccountTiles
					setup={setup}
					legend={
						transfer ? "From" : kind === "income" ? "Received in" : "Paid from"
					}
					value={account}
					onChange={setAccount}
					allow={(a) => transfer || a.type !== "loan"}
				/>
				{transfer ? (
					<>
						<AccountTiles
							setup={setup}
							legend="To"
							value={to}
							onChange={setTo}
							allow={(a) => String(a.id) !== account}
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
										onChange={setCategory}
									/>
								</Field>
							) : null}
						</div>
					</>
				) : null}
				<Problem text={error} />
				{asking && plan ? (
					<div className="actions">
						<p>Stop planning {plan.name}? Entries you already recorded stay.</p>
						<button
							type="button"
							className="danger"
							disabled={busy}
							onClick={() =>
								run(async () => {
									await send("DELETE", `plans/${id}?version=${plan.version}`);
									onSaved(`${plan.name} is no longer planned`);
								})
							}
						>
							Stop it
						</button>
						<button type="button" onClick={() => setAsking(false)}>
							Keep it
						</button>
					</div>
				) : (
					<div className="actions">
						<button type="submit" className="main" disabled={busy}>
							Save
						</button>
						{plan ? (
							<button
								type="button"
								className="danger-quiet"
								onClick={() => setAsking(true)}
							>
								Stop this payment
							</button>
						) : null}
					</div>
				)}
			</form>
		</Dialog>
	);
}

function GoalForm({
	setup,
	onClose,
	onSaved,
	goal,
}: FormProps & { goal?: Goal }) {
	const [id] = useState(() => goal?.goal_id ?? crypto.randomUUID());
	const holds = setup.accounts.filter(
		(a) =>
			(!a.archived || a.id === goal?.account_id) &&
			[...HAVE, "savings"].includes(a.type),
	);
	const pots = holds.filter((a) => a.type === "savings");
	const [name, setName] = useState(goal?.name ?? "");
	const [target, setTarget] = useState(goal ? plain(goal.target_sen) : "");
	const [account, setAccount] = useState(
		text(goal?.account_id ?? (pots.length === 1 ? pots[0].id : null)),
	);
	const [by, setBy] = useState(goal?.by_date ?? "");
	const [asking, setAsking] = useState(false);
	const { busy, error, setError, run } = useSave();
	const save = (finished: boolean, message: string) => {
		const sen = parseSen(target);
		if (!sen || sen < 0) return setError("Enter an amount above zero.");
		run(async () => {
			await send("PUT", `goals/${id}?version=${goal?.version ?? 0}`, {
				name,
				target_sen: sen,
				account_id: Number(account),
				by_date: by || null,
				finished,
			});
			onSaved(message);
		});
	};
	const finished = Boolean(goal?.finished_on);
	return (
		<Dialog title={goal ? "Edit goal" : "Add a savings goal"} onClose={onClose}>
			<form
				onSubmit={(e: Submit) => {
					e.preventDefault();
					save(finished, goal ? "Saved" : `${name} added`);
				}}
			>
				<Field label="Saving for">
					<input
						required
						maxLength={60}
						placeholder="Emergency fund"
						value={name}
						onChange={(e: Change) => setName(e.target.value)}
					/>
				</Field>
				<Field label="Target">
					<AmountInput value={target} onChange={setTarget} />
				</Field>
				<Field
					label="Kept in"
					hint="Everything in this account counts. If goals share it, the earliest date fills first."
				>
					<select
						required
						value={account}
						onChange={(e: Change) => setAccount(e.target.value)}
					>
						<option value="">Choose</option>
						{holds.map((a) => (
							<option key={a.id} value={a.id}>
								{a.name}, {money(a.balance_sen)}
							</option>
						))}
					</select>
				</Field>
				<Field label="By (optional)">
					<DateInput
						value={by}
						onChange={setBy}
						today={setup.today}
						future
						required={false}
					/>
				</Field>
				<Problem text={error} />
				{asking && goal ? (
					<div className="actions">
						<p>Delete this goal? Your money and records are not touched.</p>
						<button
							type="button"
							className="danger"
							disabled={busy}
							onClick={() =>
								run(async () => {
									await send("DELETE", `goals/${id}?version=${goal.version}`);
									onSaved("Goal deleted");
								})
							}
						>
							Delete goal
						</button>
						<button type="button" onClick={() => setAsking(false)}>
							Keep it
						</button>
					</div>
				) : (
					<div className="actions">
						<button type="submit" className="main" disabled={busy}>
							Save
						</button>
						{goal ? (
							<>
								<button
									type="button"
									disabled={busy}
									onClick={() =>
										save(
											!finished,
											finished ? "Goal reopened" : `${name} finished`,
										)
									}
								>
									{finished ? "Reopen" : "Mark as finished"}
								</button>
								<button
									type="button"
									className="danger-quiet"
									onClick={() => setAsking(true)}
								>
									Delete
								</button>
							</>
						) : null}
					</div>
				)}
			</form>
		</Dialog>
	);
}

export function Plans({ setup, stamp, onSaved, onRecord }: ScreenProps) {
	const { data, error } = useLoad<PlansData>("plans", stamp);
	const [plan, setPlan] = useState<Plan | "new" | null>(null);
	const [goal, setGoal] = useState<Goal | "new" | null>(null);
	const { error: problem, run } = useSave();
	if (!setup.accounts.some((a) => !a.archived))
		return (
			<p>
				Add an account first. <a href="#home">Start on Home</a>
			</p>
		);
	if (!data) return <Problem text={error} />;
	const find = (key: string) => data.plans.find((p) => p.plan_id === key);
	const skip = (d: Due) =>
		run(async () => {
			await send("PUT", `plans/${d.plan_id}/skip`, { due: d.due });
			onSaved(`${find(d.plan_id)?.name} skipped for ${dateWords(d.due)}`);
		});
	const done = (message: string) => {
		setPlan(null);
		setGoal(null);
		onSaved(message);
	};
	const live = data.plans.filter((p) => p.next);
	const over = data.plans.filter((p) => !p.next);
	return (
		<>
			<Problem text={error || problem} />
			<div className="plans-columns">
				<section className="glass">
					<div className="heading">
						<h2>Coming up</h2>
						<button type="button" onClick={() => setPlan("new")}>
							Plan a payment
						</button>
					</div>
					{data.due.length ? (
						<>
							<DueStrip
								today={setup.today}
								marks={data.due.map((d) => ({
									due: d.due,
									kind: find(d.plan_id)?.kind ?? "expense",
								}))}
							/>
							<DueRows
								data={data}
								due={data.due}
								setup={setup}
								onRecord={onRecord}
								onSkip={skip}
							/>
							<small>
								The next 60 days. Nothing is recorded until you press Record.
							</small>
						</>
					) : (
						<p>
							Nothing is due in the next 60 days. Add rent, bills, subscriptions
							or your pay, and they will appear here.
						</p>
					)}
				</section>
				<section>
					<div className="heading">
						<h2>Savings goals</h2>
						<button type="button" onClick={() => setGoal("new")}>
							Add a goal
						</button>
					</div>
					{data.goals.length ? null : (
						<p>
							Set a target and a date. Progress follows the balance of the
							account you keep it in.
						</p>
					)}
					{data.goals.map((g) => (
						<div key={g.goal_id} className="goal-row">
							<GoalBar goal={g} />
							<button
								type="button"
								className="quiet"
								aria-label={`Edit goal ${g.name}`}
								onClick={() => setGoal(g)}
							>
								Edit
							</button>
						</div>
					))}
				</section>
			</div>
			{data.plans.length ? <h2>All planned payments</h2> : null}
			<ul className="rows">
				{[...live, ...over].map((p) => (
					<li key={p.plan_id}>
						<Icon name={planIcon(p, setup)} />
						<span>
							{p.name}
							<small>
								{REPEATS[`${p.unit} ${p.step}`]} ·{" "}
								{p.next ? `next ${dateWords(p.next)}` : "finished"}
								{p.last && p.next ? ` · ends ${dateWords(p.last)}` : ""}
							</small>
						</span>
						<span className="money">{signed(p)}</span>
						<button
							type="button"
							aria-label={`Edit ${p.name}`}
							onClick={() => setPlan(p)}
						>
							Edit
						</button>
					</li>
				))}
			</ul>
			{data.skipped.length ? (
				<>
					<h2>Skipped</h2>
					<ul className="rows">
						{data.skipped.map((d) => (
							<li key={`${d.plan_id} ${d.due}`}>
								<span>
									{find(d.plan_id)?.name}
									<small>{dateWords(d.due)}</small>
								</span>
								<button
									type="button"
									aria-label={`Bring back ${find(d.plan_id)?.name}, ${dateWords(d.due)}`}
									onClick={() =>
										run(async () => {
											await send(
												"DELETE",
												`plans/${d.plan_id}/skip?due=${d.due}`,
											);
											onSaved("Payment brought back");
										})
									}
								>
									Bring back
								</button>
							</li>
						))}
					</ul>
				</>
			) : null}
			{plan ? (
				<PlanForm
					setup={setup}
					plan={plan === "new" ? undefined : plan}
					onClose={() => setPlan(null)}
					onSaved={done}
				/>
			) : null}
			{goal ? (
				<GoalForm
					setup={setup}
					goal={goal === "new" ? undefined : goal}
					onClose={() => setGoal(null)}
					onSaved={done}
				/>
			) : null}
		</>
	);
}
