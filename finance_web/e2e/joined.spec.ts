// The finance app and the game together: made-up data only, joined by a practice inbox in a temporary folder.
import { type ChildProcess, spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import AxeBuilder from "@axe-core/playwright";
import { expect, type Page, test } from "@playwright/test";

const python = existsSync(".venv/Scripts/python.exe")
	? ".venv/Scripts/python.exe"
	: ".venv/bin/python";
const running: ChildProcess[] = [];
let folder = "";

async function open(page: Page, ...args: string[]) {
	const app = spawn(python, ["-m", ...args]);
	running.push(app);
	const url = await new Promise<string>((resolve, reject) => {
		app.stdout?.once("data", (d) => resolve(String(d).trim()));
		app.once("exit", () => reject(new Error(`${args[0]} did not start`)));
	});
	await expect
		.poll(() =>
			page.request.get(url).then(
				(r) => r.status(),
				() => 0,
			),
		)
		.toBe(200);
	await page.goto(url);
	return new URL(url);
}

test.beforeEach(() => {
	folder = mkdtempSync(join(tmpdir(), "joined-"));
});
test.afterEach(async () => {
	for (const app of running.splice(0)) {
		const ended = new Promise((done) => app.once("exit", done));
		if (app.kill()) await ended;
	}
	rmSync(folder, { recursive: true, force: true });
});

test("made-up records reach the game once, and nothing comes back", async ({
	page,
	context,
}) => {
	test.skip(!existsSync("game"), "the game is not beside the finance app");
	test.setTimeout(180_000);
	page.setDefaultTimeout(15_000);
	const link = join(folder, "link");
	const game = await context.newPage();
	game.setDefaultTimeout(15_000);
	const problems: string[] = [];
	for (const p of [page, game])
		p.on("pageerror", (e) => problems.push(e.message));

	await open(
		page,
		"finance",
		"--demo",
		"--no-browser",
		"--port",
		"5340",
		"--link-folder",
		link,
	);
	const at = await open(
		game,
		"game",
		"--no-browser",
		"--port",
		"5341",
		"--practice-link",
		link,
		"--folder",
		join(folder, "save"),
	);
	const headers = {
		"X-Session-Token": new URLSearchParams(at.hash.slice(1)).get("token") ?? "",
	};
	const state = async () =>
		(await game.request.get(`${at.origin}/api/game`, { headers })).json();

	// A world without records: no money, and the game says why.
	await game.getByRole("button", { name: "Make a new world" }).click();
	await expect
		.poll(async () => Boolean((await state()).game), { timeout: 120_000 })
		.toBe(true);
	expect((await state()).waiting).toContain("nothing is shared yet");

	// Sharing turns the finance app's own figures into virtual cash.
	await page.getByRole("link", { name: "Settings", exact: true }).click();
	const card = page.locator("section", {
		has: page.getByRole("heading", { name: "Virtual economy" }),
	});
	await card.getByRole("button", { name: "Share with the game" }).click();
	await expect(
		card.getByRole("button", { name: "Stop sharing" }),
	).toBeVisible();
	const first = (await state()).game;
	const shared = Number(
		/\((\d+) entr/.exec(
			(await card.locator("summary").textContent()) ?? "",
		)?.[1],
	);
	expect(first.real.received).toBe(shared);
	expect((await state()).game.real.received).toBe(shared);

	// A new entry arrives as the same amount of money, and playing never touches the inbox.
	await page.getByLabel("Type an entry").first().fill("Lunch 12.50 Bank A");
	await page.keyboard.press("Enter");
	await page.getByRole("button", { name: "Save RM" }).click();
	await expect(page.getByRole("dialog")).toHaveCount(0);
	const second = (await state()).game;
	expect(second.real.received).toBe(shared + 1);
	expect(second.real.spent - first.real.spent).toBeCloseTo(12.5, 2);

	const sum = () =>
		createHash("sha256")
			.update(readFileSync(join(link, "inbox.db")))
			.digest("hex");
	const before = sum();
	await game.reload();
	await game
		.getByRole("button", { name: /play one month/i })
		.first()
		.click();
	await expect.poll(async () => (await state()).game.played).toBe(1);
	await game.getByRole("button", { name: "Decide what to do next" }).click();
	expect((await state()).game.real.received).toBe(shared + 1);
	expect(sum()).toBe(before);

	await game
		.getByRole("button", { name: /real life/i })
		.first()
		.click();
	await expect(
		game.getByRole("button", { name: "Check for new records" }),
	).toBeVisible();
	await game.waitForTimeout(500);
	expect((await new AxeBuilder({ page: game }).analyze()).violations).toEqual(
		[],
	);
	if (process.env.SHOTS)
		await game.screenshot({ path: `${process.env.SHOTS}/joined.png` });
	expect(problems).toEqual([]);
});
