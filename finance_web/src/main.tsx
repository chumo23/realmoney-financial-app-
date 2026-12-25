import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { type Entry, type Setup, useLoad } from "./api";
import { AccountForm, EntryDetails, EntryForm, RefundForm } from "./forms";
import {
	Accounts,
	Budgets,
	History,
	Home,
	Settings,
	Statements,
} from "./screens";
import "./style.css";

const PAGES = [
	"home",
	"history",
	"statements",
	"budgets",
	"accounts",
	"settings",
];
type Open = { what: "add" | "details" | "edit" | "refund"; entry?: Entry };

function App() {
	const [route, setRoute] = useState(location.hash.slice(1));
	const [stamp, setStamp] = useState(0);
	const [open, setOpen] = useState<Open | null>(null);
	const [message, setMessage] = useState("");
	const { data: setup, error } = useLoad<Setup>("setup", stamp);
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

	if (error || !setup)
		return (
			<main>
				<p role={error ? "alert" : "status"}>{error || "Opening"}</p>
			</main>
		);
	const [name, id] = route.split("/");
	const page = PAGES.includes(name) ? name : "home";
	const saved = (text: string) => {
		setOpen(null);
		setMessage(text);
		setStamp((s) => s + 1);
	};
	const close = () => setOpen(null);
	const props = {
		setup,
		stamp,
		onSaved: saved,
		onOpen: (entry: Entry) => setOpen({ what: "details", entry }),
	};
	const form = { setup, onClose: close, onSaved: saved };
	const account = page === "accounts" && id ? Number(id) : null;
	const opening = setup.accounts.find(
		(a) => a.opening.entry_id === open?.entry?.entry_id,
	);
	return (
		<>
			<header className="top">
				<strong className="mark">Real money</strong>
				<nav aria-label="Screens">
					{PAGES.map((p) => (
						<a
							key={p}
							href={`#${p}`}
							aria-current={p === page ? "page" : undefined}
						>
							{p[0].toUpperCase() + p.slice(1)}
						</a>
					))}
				</nav>
				{setup.accounts.some((a) => !a.archived) ? (
					<button
						type="button"
						className="main"
						onClick={() => setOpen({ what: "add" })}
					>
						Add entry
					</button>
				) : null}
			</header>
			<main key={route}>
				{page === "home" ? <Home {...props} /> : null}
				{page === "history" ? <History {...props} /> : null}
				{page === "statements" ? <Statements {...props} /> : null}
				{page === "budgets" ? <Budgets {...props} /> : null}
				{page === "accounts" ? <Accounts {...props} chosen={account} /> : null}
				{page === "settings" ? <Settings {...props} /> : null}
			</main>
			<p role="status" className="message">
				{message}
			</p>
			{open?.what === "add" ? (
				<EntryForm {...form} account={account ?? undefined} />
			) : null}
			{open?.what === "details" && open.entry ? (
				<EntryDetails
					{...form}
					entry={open.entry}
					onEdit={() => setOpen({ what: "edit", entry: open.entry })}
					onRefund={() => setOpen({ what: "refund", entry: open.entry })}
				/>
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
		</>
	);
}

createRoot(document.getElementById("app") as HTMLElement).render(<App />);
