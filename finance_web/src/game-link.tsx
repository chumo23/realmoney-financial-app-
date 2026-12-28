import { useState } from "react";
import { send, useLoad, useSave } from "./api";
import { dateWords, money } from "./money";
import { Field, Problem } from "./parts";

type Change = { target: HTMLInputElement };
type Submit = { preventDefault: () => void };

interface Row {
	id: string;
	kind: "income" | "expense" | "refund" | "loan_interest" | "fee";
	date: string;
	amount_sen: number;
}

interface Status {
	on: boolean;
	start: string;
	fixed: boolean;
	problem: boolean;
	count: number;
	rows: Row[];
}

const WORDS = {
	income: "Income",
	expense: "Expense",
	refund: "Refund",
	loan_interest: "Loan interest",
	fee: "Fee",
};

/** Settings on the PC: share a bare copy of income and spending with the game, or stop. */
export function GameSettings({ onSaved }: { onSaved: (text: string) => void }) {
	const [stamp, setStamp] = useState(0);
	const [start, setStart] = useState("");
	const { data: status } = useLoad<Status | null>(
		`game?start=${encodeURIComponent(start)}`,
		stamp,
	);
	const { busy, error, run } = useSave();
	const change = (method: string, body: unknown, done: string) =>
		run(async () => {
			await send(method, "game", body);
			setStamp(stamp + 1);
			onSaved(done);
		});
	if (!status) return null;
	const { on, count, rows } = status;
	return (
		<section>
			<h2>Virtual economy</h2>
			<p>
				{on
					? `The game gets your income and spending from ${dateWords(status.start)} on. Nothing in the game can change your records.`
					: "Let your real income and spending move your virtual money. The copy goes one way, so nothing in the game can change your records."}
			</p>
			{status.problem ? (
				<Problem text="The game's copy could not be updated. Your records are safe. Stop sharing, then share again." />
			) : null}
			<form
				onSubmit={(e: Submit) => {
					e.preventDefault();
					change(
						"PUT",
						{ start: start || status.start },
						"Sharing with the game",
					);
				}}
			>
				{status.fixed ? null : (
					<Field
						label="Share entries from"
						hint="This date cannot be changed later. Earlier entries stay out of the game."
					>
						<input
							type="date"
							required
							defaultValue={status.start}
							onChange={(e: Change) => setStart(e.target.value)}
						/>
					</Field>
				)}
				<details>
					<summary>
						{on ? "See what the game has" : "See what the game would get"} (
						{count} {count === 1 ? "entry" : "entries"})
					</summary>
					<p>
						<small>
							Each row also carries a random ID. Names, notes, categories and
							accounts are never shared.
							{count > rows.length
								? ` The latest ${rows.length} are shown.`
								: ""}
						</small>
					</p>
					<table>
						<thead>
							<tr>
								<th scope="col">Date</th>
								<th scope="col">Kind</th>
								<th scope="col">Amount</th>
							</tr>
						</thead>
						<tbody>
							{rows.map((r) => (
								<tr key={r.id}>
									<th scope="row">{dateWords(r.date)}</th>
									<td>{WORDS[r.kind]}</td>
									<td className="money">{money(r.amount_sen)}</td>
								</tr>
							))}
						</tbody>
					</table>
				</details>
				<Problem text={error} />
				<div className="actions">
					{on ? (
						<button
							type="button"
							disabled={busy}
							onClick={() => change("DELETE", undefined, "Sharing stopped")}
						>
							Stop sharing
						</button>
					) : (
						<button type="submit" disabled={busy}>
							Share with the game
						</button>
					)}
				</div>
			</form>
			{on ? (
				<p>
					<small>
						If you stop, the game keeps what it already has and gets nothing
						new.
					</small>
				</p>
			) : null}
		</section>
	);
}
