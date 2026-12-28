import { Fragment, type ReactNode, useEffect, useState } from "react";
import { type Entry, type Plan, type Setup, send, useLoad } from "./api";
import { Checks, ChecksNotice } from "./checks";
import { AccountForm, EntryDetails, EntryForm, RefundForm } from "./forms";
import { GameFrame, useGame, useHeldOpen } from "./game";
import { Home } from "./home";
import { monthWords } from "./money";
import { Icon, type IconName } from "./parts";
import { PlanForm, Plans } from "./plans";
import {
	Accounts,
	Budgets,
	HAVE,
	History,
	Settings,
	Statements,
} from "./screens";
import "./style.css";

const PAGES: IconName[] = [
	"home",
	"history",
	"statements",
	"budgets",
	"plans",
	"accounts",
	"settings",
];
type Open = {
	what: "add" | "details" | "edit" | "refund" | "repeat" | "record";
	entry?: Entry;
	planned?: { plan: Plan; due: string };
};

/** The phone passes its own settings, a line about the last sync, and a number that goes up when one brings news. */
export function App({
	settings,
	strip,
	news = 0,
	onChange,
}: {
	settings?: (onSaved: (text: string) => void) => ReactNode;
	strip?: ReactNode;
	news?: number;
	onChange?: () => void;
}) {
	const [route, setRoute] = useState(location.hash.slice(1));
	const [saves, setStamp] = useState(0);
	const stamp = saves + news;
	const [open, setOpen] = useState<Open | null>(null);
	const [typed, setTyped] = useState("");
	const [message, setMessage] = useState("");
	const { data: setup, error } = useLoad<Setup>("setup", stamp);
	const onPc = !settings;
	const playing = onPc && route === "game";
	const game = useGame(onPc, playing);
	const [last, setLast] = useState("home");
	useHeldOpen(onPc);
	useEffect(() => {
		if (route && route !== "game") setLast(route);
	}, [route]);
	useEffect(() => {
		const follow = () => {
			setRoute(location.hash.slice(1));
			window.scrollTo(0, 0);
		};
		addEventListener("hashchange", follow);
		return () => removeEventListener("hashchange", follow);
	}, []);
	useEffect(() => {
		if (!message) return;
		const timer = setTimeout(() => setMessage(""), 5000);
		return () => clearTimeout(timer);
	}, [message]);

	// Show what a phone brought in while this window was open.
	useEffect(() => {
		if (settings) return;
		let last: string | undefined;
		const look = () =>
			send("GET", "phone")
				.then((r) => r.json())
				.then(({ phone }) => {
					const at = phone?.synced_at ?? "";
					if (last !== undefined && at !== last) setStamp((s) => s + 1);
					last = at;
				})
				.catch(() => undefined);
		look();
		const timer = setInterval(look, 10_000);
		return () => clearInterval(timer);
	}, [settings]);

	if (error || !setup)
		return (
			<main>
				<p role={error ? "alert" : "status"}>{error || "Opening"}</p>
			</main>
		);
	const [name, id] = route.split("/");
	const checking = name === "checks";
	const page = PAGES.find((p) => p === name) ?? "home";
	const saved = (text: string) => {
		setOpen(null);
		setMessage(text);
		setTyped("");
		setStamp((s) => s + 1);
		onChange?.();
	};
	const close = () => setOpen(null);
	const props = {
		setup,
		stamp,
		onSaved: saved,
		onOpen: (entry: Entry) => setOpen({ what: "details", entry }),
		onRecord: (plan: Plan, due: string) =>
			setOpen({ what: "record", planned: { plan, due } }),
	};
	const form = { setup, onClose: close, onSaved: saved };
	const chosen = id ? Number(id) : null;
	const account =
		page === "accounts"
			? setup.accounts.find((a) => a.id === chosen)
			: undefined;
	const opening = setup.accounts.find(
		(a) => a.opening.entry_id === open?.entry?.entry_id,
	);
	const usual = setup.accounts.filter((a) => !a.archived && a.type !== "loan");
	const example = usual.find((a) => HAVE.includes(a.type)) ?? usual[0];
	const title = checking
		? "Please check"
		: page === "home"
			? monthWords(setup.today.slice(0, 7))
			: page === "statements"
				? "Monthly statement"
				: (account?.name ?? page[0].toUpperCase() + page.slice(1));
	const top = (
		<header className="top">
			<h1>{title}</h1>
			<strong className="mark">
				<Icon name="accounts" size={16} />
				Real money
			</strong>
			{setup.accounts.some((a) => !a.archived) ? (
				<form
					className="quick"
					onSubmit={(e: { preventDefault: () => void }) => {
						e.preventDefault();
						setOpen({ what: "add" });
					}}
				>
					<input
						aria-label="Type an entry"
						autoComplete="off"
						placeholder={`Lunch 12.50 ${example?.name ?? ""}`}
						value={typed}
						onChange={(e: { target: HTMLInputElement }) =>
							setTyped(e.target.value)
						}
					/>
					<button type="submit" className="main">
						<Icon name="plus" size={18} />
						Add entry
					</button>
				</form>
			) : null}
		</header>
	);
	const frame = game ? (
		<GameFrame key="game" status={game} shown={playing} back={last} />
	) : null;
	if (playing && game) return <>{[null, frame]}</>;
	const screens = (
		<Fragment key="screens">
			<nav className="rail" aria-label="Screens">
				{PAGES.map((p) => (
					<a
						key={p}
						href={`#${p}`}
						aria-current={p === page && !checking ? "page" : undefined}
					>
						<Icon name={p} size={21} />
						{p[0].toUpperCase() + p.slice(1)}
					</a>
				))}
				{game ? (
					<a href="#game" className="to-game">
						<Icon name="game" size={21} />
						Game
					</a>
				) : null}
			</nav>
			<main key={route} className={checking ? "checks" : page}>
				{strip}
				{checking || page !== "home" ? top : null}
				{checking ? null : <ChecksNotice stamp={stamp} />}
				{checking ? <Checks {...props} /> : null}
				{page === "home" && !checking ? <Home {...props} top={top} /> : null}
				{page === "history" ? <History {...props} chosen={chosen} /> : null}
				{page === "statements" ? <Statements {...props} /> : null}
				{page === "budgets" ? <Budgets {...props} /> : null}
				{page === "plans" ? <Plans {...props} /> : null}
				{page === "accounts" ? <Accounts {...props} chosen={chosen} /> : null}
				{page === "settings" ? (
					<Settings {...props} own={settings?.(saved)} />
				) : null}
			</main>
			<p role="status" className="message">
				{message}
			</p>
			{open?.what === "add" ? (
				<EntryForm {...form} account={account?.id} typed={typed} />
			) : null}
			{open?.what === "details" && open.entry ? (
				<EntryDetails
					{...form}
					entry={open.entry}
					onEdit={() => setOpen({ what: "edit", entry: open.entry })}
					onRefund={() => setOpen({ what: "refund", entry: open.entry })}
					onRepeat={() => setOpen({ what: "repeat", entry: open.entry })}
				/>
			) : null}
			{open?.what === "repeat" ? (
				<PlanForm {...form} from={open.entry} />
			) : null}
			{open?.what === "record" ? (
				<EntryForm {...form} planned={open.planned} />
			) : null}
			{open?.what === "edit" && open.entry ? (
				opening ? (
					<AccountForm {...form} account={opening} />
				) : (
					<EntryForm {...form} entry={open.entry} />
				)
			) : null}
			{open?.what === "refund" && open.entry ? (
				<RefundForm {...form} entry={open.entry} />
			) : null}
		</Fragment>
	);
	return <>{[screens, frame]}</>;
}
