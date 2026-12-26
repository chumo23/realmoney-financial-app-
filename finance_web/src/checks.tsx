import { useState } from "react";
import {
	type Check,
	type Entry,
	type Setup,
	send,
	useLoad,
	useSave,
	type Version,
} from "./api";
import { BalanceForm } from "./forms";
import { dateWords, money, monthWords } from "./money";
import { EntryRows, entryLine, names, Problem } from "./parts";
import type { ScreenProps } from "./screens";

/** Shown on every screen while something waits for an answer. */
export function ChecksNotice({ stamp }: { stamp: number }) {
	const count = useLoad<Check[]>("checks", stamp).data?.length;
	return count ? (
		<p className="notice">
			<a href="#checks">
				{count === 1 ? "1 thing" : `${count} things`} to check
			</a>{" "}
			after your devices synced
		</p>
	) : null;
}

const when = (at: string) =>
	new Date(at).toLocaleString("en-GB", {
		day: "numeric",
		month: "short",
		hour: "numeric",
		minute: "2-digit",
	});

/** One version of anything, in words. */
function describe(kind: string, v: Version, setup: Setup): string {
	const { data } = v;
	const { account, category } = names(setup);
	const sen = (value: unknown) => money(value as number);
	if (v.deleted) return kind === "skip" ? "Not skipped" : "Deleted";
	switch (kind) {
		case "entry": {
			const entry = data as unknown as Entry;
			const { title, detail } = entryLine(entry, setup);
			return [sen(entry.amount_sen), title, dateWords(entry.date), ...detail]
				.filter(Boolean)
				.join(" · ");
		}
		case "plan":
			return [
				data.name,
				sen(data.amount_sen),
				account(data.account_id as number),
				category(data.category_id as number | null),
				`every ${data.step === 1 ? "" : `${data.step} `}${data.unit}${data.step === 1 ? "" : "s"}`.replace(
					"every once",
					"once",
				),
				`from ${dateWords(data.first as string)}`,
			]
				.filter(Boolean)
				.join(" · ");
		case "goal":
			return [
				data.name,
				sen(data.target_sen),
				account(data.account_id as number),
				data.by_date ? `by ${dateWords(data.by_date as string)}` : "",
				data.finished_on ? "finished" : "",
			]
				.filter(Boolean)
				.join(" · ");
		case "budget":
			return data.limit_sen === null ? "No limit" : sen(data.limit_sen);
		case "skip":
			return "Skipped";
		default:
			return `${data.name}${data.archived ? (kind === "account" ? " · closed" : " · hidden") : ""}`;
	}
}

function editedTitle(check: Check & { type: "edited" }, setup: Setup): string {
	const [top] = check.versions;
	switch (check.kind) {
		case "entry":
			return entryLine(top.data as unknown as Entry, setup).title;
		case "budget":
			return `Budget from ${monthWords(check.item.split("|")[1])}`;
		case "skip":
			return `Payment due ${dateWords(check.item.split("|")[1])}`;
		default:
			return String(top.data.name);
	}
}

function Edited({
	check,
	setup,
	onAnswer,
	busy,
}: {
	check: Check & { type: "edited" };
	setup: Setup;
	onAnswer: (keep: string) => void;
	busy: boolean;
}) {
	return (
		<>
			<h2>{editedTitle(check, setup)}</h2>
			<p>This was changed on both devices. Which one is right?</p>
			<ul className="rows">
				{check.versions.map((v, n) => (
					<li key={v.id}>
						<span>
							{describe(check.kind, v, setup)}
							<small>
								{v.device ? `${v.device}, ` : ""}
								{when(v.recorded_at)}
								{n === 0 ? " · counts now" : ""}
							</small>
						</span>
						<button
							type="button"
							disabled={busy}
							onClick={() => onAnswer(v.id)}
						>
							Keep this one
						</button>
					</li>
				))}
			</ul>
		</>
	);
}

type Words = { title: string; text: string; fine: string };

function words(check: Exclude<Check, { type: "edited" }>, setup: Setup): Words {
	const { account, category } = names(setup);
	switch (check.type) {
		case "twice":
			return {
				title: "The same thing twice?",
				text: "Each device recorded one of these. If it happened once, open one and delete it.",
				fine: "Both are real",
			};
		case "balance":
			return {
				title: `Balance of ${account(check.entries[0]?.account_id)}`,
				text: "You matched this balance before entries from the other device arrived, so they may be counted twice. Compare it with the real account.",
				fine: "The balance is right",
			};
		case "refund":
			return {
				title: "A refund that does not fit",
				text: "The refunds are more than the purchase, dated before it, or the purchase was deleted on the other device.",
				fine: "It is right",
			};
		case "early":
			return {
				title: "Before the starting date",
				text: "This entry is dated before its account's opening balance, so it may be counted twice.",
				fine: "It is right",
			};
		case "paid":
			return {
				title: "One payment recorded twice?",
				text: `Both are for the payment due ${dateWords(check.due ?? "")}. If you paid once, open one and delete it.`,
				fine: "Both are real",
			};
		case "skipped":
			return {
				title: "Paid and skipped",
				text: `The payment due ${dateWords(check.due ?? "")} was recorded on one device and skipped on the other. It counts as paid. If you did not pay it, open it and delete it.`,
				fine: "It was paid",
			};
		case "closed": {
			const a = setup.accounts.find((x) => x.id === check.account_id);
			return {
				title: `${a?.name} is closed`,
				text: `The other device used it, so it now holds ${money(a?.balance_sen ?? 0)}. You can open it again in Accounts.`,
				fine: "Leave it closed",
			};
		}
		case "name": {
			const label = (check.kind === "account" ? account : category)(check.id);
			return {
				title: `Two ${check.kind === "account" ? "accounts" : "categories"} with one name`,
				text: `Both devices added one, so the later is now called ${label}. You can rename it in ${check.kind === "account" ? "Accounts" : "Settings"}.`,
				fine: "Keep this name",
			};
		}
	}
}

export function Checks({ setup, stamp, onSaved, onOpen }: ScreenProps) {
	const { data, error } = useLoad<Check[]>("checks", stamp);
	const { busy, error: failed, run } = useSave();
	const [matching, setMatching] = useState<number | null>(null);
	const answer = (key: string, keep?: string) =>
		run(async () => {
			await send("POST", "checks", { key, keep: keep ?? null });
			onSaved("Settled");
		});
	const account = setup.accounts.find((a) => a.id === matching);
	return (
		<>
			<Problem text={error || failed} />
			{data && !data.length ? <p>Nothing to check.</p> : null}
			{data?.map((check) => {
				if (check.type === "edited")
					return (
						<section key={check.key} className="glass">
							<Edited
								check={check}
								setup={setup}
								busy={busy}
								onAnswer={(keep) => answer(check.key, keep)}
							/>
						</section>
					);
				const { title, text, fine } = words(check, setup);
				return (
					<section key={check.key} className="glass">
						<h2>{title}</h2>
						<p>{text}</p>
						{"entries" in check ? (
							<EntryRows
								entries={check.entries}
								setup={setup}
								onOpen={onOpen}
							/>
						) : null}
						<div className="actions">
							{check.type === "balance" ? (
								<button
									type="button"
									onClick={() => setMatching(check.entries[0].account_id)}
								>
									Match the balance again
								</button>
							) : null}
							<button
								type="button"
								disabled={busy}
								onClick={() => answer(check.key)}
							>
								{fine}
							</button>
						</div>
					</section>
				);
			})}
			{account ? (
				<BalanceForm
					account={account}
					onClose={() => setMatching(null)}
					onSaved={(text) => {
						setMatching(null);
						onSaved(text);
					}}
				/>
			) : null}
		</>
	);
}
