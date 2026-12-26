import { type ReactNode, useState } from "react";
import type { BudgetRow, Category, Line, StatementData } from "./api";
import { dateWords, money, monthWords } from "./money";
import { shiftDay } from "./quick";

const pct = (share: number) => `${(share * 100).toFixed(2)}%`;
const bare = (sen: number) => money(sen).replace("RM ", "");
const daysIn = (month: string) => {
	const [y, m] = month.split("-").map(Number);
	return new Date(Date.UTC(y, m, 0)).getUTCDate();
};

/** Net worth, or one balance, at the end of each day. */
export function TrendChart({
	first,
	line,
	name,
}: {
	first: string;
	line: number[];
	name: string;
}) {
	const [at, setAt] = useState<number | null>(null);
	const top = Math.max(...line);
	const low = Math.min(...line);
	const pad = (top - low || Math.abs(top) || 100) * 0.08;
	const [high, floor] = [top + pad, low - pad];
	const x = (i: number) => i / (line.length - 1);
	const y = (v: number) => (high - v) / (high - floor);
	const path = line
		.map((v, i) =>
			i
				? `H${(x(i) * 600).toFixed(1)}V${(y(v) * 190).toFixed(1)}`
				: `M0 ${(y(v) * 190).toFixed(1)}`,
		)
		.join("");
	const i = Math.min(at ?? line.length - 1, line.length - 1);
	const day = (n: number) => shiftDay(first, n);
	const months = line
		.map((_, n) => ({ n, date: day(n) }))
		.filter(({ n, date }) => n === 0 || date.endsWith("-01"))
		.filter(({ n }, k, all) => k > 0 || !all[1] || all[1].n - n > 12);
	return (
		<figure
			className="trend"
			onPointerMove={(e: { currentTarget: HTMLElement; clientX: number }) => {
				const box = e.currentTarget.getBoundingClientRect();
				const share = (e.clientX - box.left) / box.width;
				setAt(Math.round(Math.max(0, Math.min(1, share)) * (line.length - 1)));
			}}
			onPointerLeave={() => setAt(null)}
		>
			<svg
				role="img"
				aria-label={`${name} went from ${money(line[0])} on ${dateWords(first)} to ${money(line[line.length - 1])} today`}
				viewBox="0 0 600 190"
				preserveAspectRatio="none"
			>
				<defs>
					<linearGradient
						id="trend-line"
						gradientUnits="userSpaceOnUse"
						x1="0"
						x2="600"
					>
						<stop offset="0" className="stop-violet" />
						<stop offset="1" className="stop-green" />
					</linearGradient>
					<linearGradient id="trend-fill" x2="0" y2="1">
						<stop offset="0" className="stop-green" stopOpacity="0.2" />
						<stop offset="1" className="stop-green" stopOpacity="0" />
					</linearGradient>
				</defs>
				{low < 0 && top > 0 ? (
					<path className="zero" d={`M0 ${(y(0) * 190).toFixed(1)}H600`} />
				) : null}
				<path fill="url(#trend-fill)" d={`${path}V190H0Z`} />
				<path className="stroke" stroke="url(#trend-line)" d={path} />
			</svg>
			{low < 0 && top > 0 ? (
				<small className="zero-label" style={{ top: `${y(0) * 190}px` }}>
					Zero
				</small>
			) : null}
			<span
				className="dot"
				style={{ left: pct(x(i)), top: `${y(line[i]) * 190}px` }}
			/>
			<span
				className="tip money"
				style={{
					left: pct(x(i)),
					top: `${y(line[i]) * 190}px`,
					transform: `translate(${(-x(i) * 100).toFixed(0)}%, ${y(line[i]) > 0.7 ? "-44px" : "18px"})`,
				}}
			>
				{dateWords(day(i)).replace(/ \d{4}$/, "")} · {money(line[i])}
			</span>
			{months.map(({ n, date }) => (
				<small
					key={date}
					className="axis"
					style={x(n) > 0.92 ? { right: 0 } : { left: pct(x(n)) }}
				>
					{monthWords(date.slice(0, 7)).slice(0, 3)}
				</small>
			))}
		</figure>
	);
}

const ribbon = (
	x0: number,
	y0: number,
	h0: number,
	x1: number,
	y1: number,
	h1: number,
) => {
	const m = (x0 + x1) / 2;
	return `M${x0} ${y0}C${m} ${y0} ${m} ${y1} ${x1} ${y1}V${y1 + h1}C${m} ${y1 + h1} ${m} ${y0 + h0} ${x0} ${y0 + h0}Z`;
};

/** Combine everything after the largest few, so the chart stays readable. */
function largest(lines: Line[], most: number): Line[] {
	const kept = lines.filter((l) => l.sen > 0);
	if (kept.length <= most) return kept;
	const rest = kept.slice(most - 1);
	return [
		...kept.slice(0, most - 1),
		{
			name: `${rest.length} smaller`,
			sen: rest.reduce((t, l) => t + l.sen, 0),
		},
	];
}

/** Where this month's money came from and went. Ribbon thickness is the amount. */
export function MoneyFlow({
	statement: s,
	budgets,
	categories,
}: {
	statement: StatementData;
	budgets: BudgetRow[];
	categories: Category[];
}) {
	const [chosen, setChosen] = useState("");
	const sources = largest(s.income, 4);
	const targets = largest(s.spending, 9);
	const income = sources.reduce((t, l) => t + l.sen, 0);
	const spent = targets.reduce((t, l) => t + l.sen, 0);
	if (!income && !spent)
		return (
			<p className="nothing">
				Add income or spending this month to see where the money goes.
			</p>
		);
	const kept = Math.max(income - spent, 0);
	if (spent > income)
		sources.push({ name: "Money from before", sen: spent - income });
	const total = Math.max(income, spent);
	const scale = 220 / total;
	const single = sources.length === 1;
	const hub = single ? 0 : 200;
	const middle = 420;

	// Left side
	const gap = 14;
	const leftHeight = 220 + (sources.length - 1) * gap;
	let sy = 0;
	let hy = (leftHeight - 220) / 2;
	const hubTop = single ? 14 : hy;
	const inflow = sources.map((l) => {
		const h = l.sen * scale;
		const at = { ...l, h, y: sy, to: hy };
		sy += h + gap;
		hy += h;
		return at;
	});
	const keptH = kept * scale;
	const spentH = spent * scale;
	const spentTop = keptH ? keptH + 34 : hubTop;

	// Right side: every row is tall enough for its label
	let ry = 0;
	let my = spentTop;
	const outflow = targets.map((l) => {
		const h = l.sen * scale;
		const slot = Math.max(h + 6, 32);
		const at = {
			...l,
			h,
			y: ry + (slot - h) / 2,
			slot: ry + slot / 2,
			from: my,
		};
		ry += slot;
		my += h;
		return at;
	});
	const height = Math.ceil(Math.max(leftHeight, spentTop + spentH, ry, 240));
	const sel = outflow.find((l) => l.name === chosen);
	const row = budgets.find((b) => b.name === chosen);
	const category = categories.find(
		(c) => c.kind === "expense" && c.name === chosen,
	);
	const share = (part: number, whole: number) =>
		`${Math.round((part / whole) * 100)}%`;
	const label = (
		name: string,
		sen: number,
		style: Record<string, string>,
	): ReactNode => (
		<span key={name} className="node" style={style}>
			<span>{name}</span>
			<span className="money">{money(sen)}</span>
		</span>
	);
	return (
		<>
			<p className="readout" aria-live="polite">
				{sel ? (
					<>
						{sel.name}: {money(sel.sen)}, {share(sel.sen, spent)} of spending
						{row?.limit_sen
							? `, ${money(Math.abs(row.limit_sen - row.spent_sen))} ${row.spent_sen > row.limit_sen ? "over" : "left"}`
							: ""}
						{category ? (
							<>
								{" "}
								<a href={`#history/${category.id}`}>See entries</a>
							</>
						) : null}
					</>
				) : spent > income ? (
					`Spending is ${money(spent - income)} more than income so far.`
				) : spent ? (
					`You kept ${share(kept, income)} of this month's income. Choose a category for detail.`
				) : (
					"No spending recorded this month."
				)}
			</p>
			<div className="scroll">
				<div className="flow" style={{ height: `${height}px` }}>
					<svg
						role="img"
						aria-label={`Income ${money(s.income_sen)}, spending ${money(s.spent_sen)}, net ${money(s.net_sen)}`}
						viewBox={`0 0 1000 ${height}`}
						preserveAspectRatio="none"
					>
						<defs>
							<linearGradient id="flow-kept">
								<stop offset="0" className="stop-green" stopOpacity="0.34" />
								<stop offset="1" className="stop-teal" stopOpacity="0.5" />
							</linearGradient>
							<linearGradient id="flow-spent">
								<stop offset="0" className="stop-green" stopOpacity="0.34" />
								<stop offset="0.45" className="stop-mix" stopOpacity="0.5" />
								<stop offset="1" className="stop-coral" stopOpacity="0.55" />
							</linearGradient>
						</defs>
						{single
							? null
							: inflow.map((l) => (
									<g key={l.name}>
										<path
											className="green-soft"
											d={ribbon(10, l.y, l.h, hub, l.to, l.h)}
										/>
										<rect
											className="green"
											y={l.y}
											width="10"
											height={Math.max(l.h, 2)}
										/>
									</g>
								))}
						<rect
							className="green"
							x={hub}
							y={hubTop}
							width="11"
							height="220"
						/>
						{keptH ? (
							<>
								<path
									fill="url(#flow-kept)"
									d={ribbon(hub + 11, hubTop, keptH, middle, 0, keptH)}
								/>
								<rect
									className="teal"
									x={middle}
									width="11"
									height={Math.max(keptH, 2)}
								/>
							</>
						) : null}
						{spentH ? (
							<>
								<path
									fill="url(#flow-spent)"
									d={ribbon(
										hub + 11,
										hubTop + keptH,
										spentH,
										middle,
										spentTop,
										spentH,
									)}
								/>
								<rect
									className="coral"
									x={middle}
									y={spentTop}
									width="11"
									height={Math.max(spentH, 2)}
								/>
							</>
						) : null}
						{outflow.map((l, n) => (
							<g
								key={l.name}
								className={`out tone${n % 4} ${chosen ? (l.name === chosen ? "on" : "off") : ""}`}
							>
								<path d={ribbon(middle + 11, l.from, l.h, 770, l.y, l.h)} />
								<rect x="770" y={l.y} width="8" height={Math.max(l.h, 2)} />
							</g>
						))}
					</svg>
					{single
						? label(sources[0].name, sources[0].sen, {
								left: "2.6%",
								top: "34px",
							})
						: inflow.map((l) =>
								label(l.name, l.sen, {
									left: "2%",
									top: `${Math.max(l.y + l.h / 2 - 21, 0)}px`,
								}),
							)}
					{kept
						? label("Kept", kept, {
								right: "59.5%",
								top: `${Math.max(keptH / 2 - 23, 0)}px`,
								textAlign: "right",
							})
						: null}
					{spent
						? label("Spent", spent, {
								right: "59.5%",
								top: `${spentTop + Math.max(spentH / 2 - 23, 0)}px`,
								textAlign: "right",
							})
						: null}
					{outflow.map((l) => (
						<button
							key={l.name}
							type="button"
							aria-pressed={l.name === chosen}
							style={{ top: `${l.slot - 16}px` }}
							onClick={() => setChosen(l.name === chosen ? "" : l.name)}
						>
							<span>{l.name}</span>
							<span className="money">{bare(l.sen)}</span>
						</button>
					))}
				</div>
			</div>
		</>
	);
}

/** Steps from the net worth at the start of the month to now. */
export function BridgeChart({
	statement: s,
	worth,
}: {
	statement: StatementData;
	worth: number;
}) {
	const start = worth - s.change_sen;
	const negative = s.spending.filter((l) => l.sen < 0);
	const steps: Line[] = [
		...largest(s.income, 3),
		...largest(s.spending, 7).map((l) => ({ name: l.name, sen: -l.sen })),
		...negative.map((l) => ({ name: `${l.name} refunds`, sen: -l.sen })),
		{ name: "New accounts", sen: s.opening_sen },
		{ name: "Adjustments", sen: s.adjustment_sen },
		{ name: "Refund timing", sen: s.refund_timing_sen },
	].filter((l) => l.sen);
	let run = start;
	const bars = [
		{
			name: "Start of month",
			from: 0,
			to: start,
			text: bare(start),
			tone: "violet",
		},
		...steps.map((l) => {
			const from = run;
			run += l.sen;
			return {
				name: l.name,
				from,
				to: run,
				text: `${l.sen > 0 ? "+" : "−"}${bare(Math.abs(l.sen))}`,
				tone: l.sen > 0 ? "green" : "coral",
			};
		}),
		{ name: "Now", from: 0, to: worth, text: bare(worth), tone: "violet" },
	];
	const high = Math.max(0, ...bars.map((b) => Math.max(b.from, b.to)));
	const low = Math.min(0, ...bars.map((b) => Math.min(b.from, b.to)));
	const y = (v: number) => ((high - v) / (high - low || 1)) * 200;
	return (
		<>
			<p className="readout">
				{s.change_sen < 0 ? "This month took away " : "This month added "}
				{money(Math.abs(s.change_sen))}
			</p>
			{/* biome-ignore lint/a11y/noNoninteractiveTabindex: lets the keyboard scroll the chart */}
			<section className="scroll" aria-label="Net worth change" tabIndex={0}>
				<ul className="bridge" style={{ minWidth: `${bars.length * 88}px` }}>
					{bars.map((b) => {
						const top = y(Math.max(b.from, b.to));
						return (
							<li key={b.name}>
								<span className="money" style={{ top: `${top}px` }}>
									{b.text}
								</span>
								<span
									className={b.tone}
									style={{
										top: `${top + 22}px`,
										height: `${Math.max(Math.abs(y(b.from) - y(b.to)), 2)}px`,
									}}
								/>
								<small>{b.name}</small>
							</li>
						);
					})}
				</ul>
			</section>
		</>
	);
}

/** This month's spending on each day. Deeper colour means more, ranked within the month. */
export function DayGrid({
	today,
	spent,
}: {
	today: string;
	spent: Record<string, number>;
}) {
	const [chosen, setChosen] = useState(today);
	const month = today.slice(0, 7);
	const days = Array.from(
		{ length: daysIn(month) },
		(_, i) => `${month}-${String(i + 1).padStart(2, "0")}`,
	);
	const offset = (new Date(`${month}-01T00:00:00Z`).getUTCDay() + 6) % 7;
	const ranked = Object.values(spent)
		.filter((v) => v > 0)
		.sort((a, b) => a - b);
	const level = (sen: number) =>
		sen > 0
			? Math.ceil(((ranked.lastIndexOf(sen) + 1) / ranked.length) * 4)
			: 0;
	const words = (date: string) => {
		const sen = spent[date] ?? 0;
		return sen > 0
			? money(sen)
			: sen < 0
				? `${money(-sen)} back`
				: date > today
					? "still to come"
					: "nothing spent";
	};
	return (
		<section>
			<div className="heading">
				<h2>Spending by day</h2>
				<small aria-live="polite" className="money">
					{dateWords(chosen).slice(0, -5)}: {words(chosen)}
				</small>
			</div>
			<div className="days">
				{["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"].map((d) => (
					<small key={d} aria-hidden="true">
						{d[0]}
					</small>
				))}
				{days.map((date, i) => (
					<button
						key={date}
						type="button"
						className={`level${level(spent[date] ?? 0)} ${date > today ? "later" : ""}`}
						aria-pressed={date === chosen}
						aria-label={`${dateWords(date)}, ${words(date)}`}
						style={i ? undefined : { gridColumnStart: offset + 1 }}
						onClick={() => setChosen(date)}
					>
						{i + 1}
					</button>
				))}
			</div>
		</section>
	);
}

export function Ring({ lines }: { lines: Line[] }) {
	const total = lines.reduce((t, l) => t + l.sen, 0);
	const around = 2 * Math.PI * 46;
	let done = 0;
	const parts = lines.map((l, n) => {
		const length = (l.sen / total) * around;
		const part = { ...l, n, length, done };
		done += length;
		return part;
	});
	const share = (sen: number) => {
		const whole = Math.round((sen / total) * 100);
		return whole ? `${whole}%` : "under 1%";
	};
	return (
		<div className="ring">
			<svg aria-hidden="true" viewBox="0 0 120 120">
				{parts.map((p) => (
					<circle
						key={p.name}
						className={`part${p.n}`}
						cx="60"
						cy="60"
						r="46"
						strokeDasharray={`${Math.max(p.length - (parts.length > 1 ? 2 : 0), 1.5)} ${around}`}
						strokeDashoffset={-p.done}
					/>
				))}
			</svg>
			<ul>
				{parts.map((p) => (
					<li key={p.name}>
						<span className={`swatch part${p.n}`} />
						<span>{p.name}</span>
						<span className="money">{share(p.sen)}</span>
					</li>
				))}
			</ul>
		</div>
	);
}

/** The next five weeks as a line, with a mark on each day something is due. */
export function DueStrip({
	today,
	marks,
}: {
	today: string;
	marks: { due: string; kind: string }[];
}) {
	return (
		<ol className="strip" aria-hidden="true">
			{Array.from({ length: 35 }, (_, i) => shiftDay(today, i)).map((day) => (
				<li key={day}>
					{["expense", "transfer", "income"].map((kind) =>
						marks.some((m) => m.due === day && m.kind === kind) ? (
							<i key={kind} className={kind} />
						) : null,
					)}
					<small>
						{day === today
							? "Today"
							: day.endsWith("-01")
								? monthWords(day.slice(0, 7)).slice(0, 3)
								: marks.some((m) => m.due === day)
									? Number(day.slice(8))
									: ""}
					</small>
				</li>
			))}
		</ol>
	);
}
