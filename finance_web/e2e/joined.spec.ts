// The whole app: the records and the game in one window, with made-up data only.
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

test("one app: records reach the game once, and nothing comes back", async ({
	page,
}) => {
	test.skip(!existsSync("game"), "the game is not beside the finance app");
	test.setTimeout(180_000);
	page.setDefaultTimeout(15_000);
	const link = join(folder, "link");
	const problems: string[] = [];
	page.on("pageerror", (e) => problems.push(e.message));
	page.on("console", (m) => m.type() === "error" && problems.push(m.text()));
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
	const rail = page.getByRole("navigation", { name: "Screens" });
	const game = page.frameLocator("iframe.game");
	await rail.getByRole("link", { name: "History" }).click();
	await rail.getByRole("link", { name: "Game" }).click();
	await expect(game.getByRole("heading", { name: "Start" })).toBeVisible();
	const src = new URL(
		(await page.locator("iframe.game").getAttribute("src")) ?? "",
	);
	const headers = {
		"X-Session-Token":
			new URLSearchParams(src.hash.slice(1)).get("token") ?? "",
	};
	const state = async () =>
		(await page.request.get(`${src.origin}/api/game`, { headers })).json();

	// Nothing is shared yet, so only made-up pay is on offer. The way to change that is one click away.
	await expect(
		game.getByRole("button", { name: "Play with my shared records" }),
	).toHaveCount(0);
	if (process.env.SHOTS)
		await page.screenshot({ path: `${process.env.SHOTS}/one-start.png` });
	await game.getByRole("link", { name: "turn on sharing" }).click();
	const card = page.locator("section", {
		has: page.getByRole("heading", { name: "Virtual economy" }),
	});
	await card.getByRole("button", { name: "Share with the game" }).click();
	await expect(
		card.getByRole("button", { name: "Stop sharing" }),
	).toBeVisible();
	const shared = Number(
		/\((\d+) entr/.exec(
			(await card.locator("summary").textContent()) ?? "",
		)?.[1],
	);

	await rail.getByRole("link", { name: "Game" }).click();
	await game
		.getByRole("button", { name: "Play with my shared records" })
		.click();
	await expect
		.poll(async () => Boolean((await state()).game), { timeout: 120_000 })
		.toBe(true);
	const first = (await state()).game;
	expect(first.real.received).toBe(shared);
	expect((await state()).game.real.received).toBe(shared);
	await expect(
		game.getByRole("button", { name: "Play one month" }),
	).toBeVisible();

	// A new entry changes the virtual cash by the same amount, and the game shows it at once.
	await game.getByRole("link", { name: "My money" }).click();
	await expect(rail).toBeVisible();
	await page.getByLabel("Type an entry").first().fill("Lunch 12.50 Bank A");
	await page.keyboard.press("Enter");
	await page.getByRole("button", { name: "Save RM" }).click();
	await expect(page.getByRole("dialog")).toHaveCount(0);
	await rail.getByRole("link", { name: "Game" }).click();
	const cash = async () => (await state()).game.now.cash;
	expect(first.now.cash - (await cash())).toBeCloseTo(12.5, 2);

	// Playing never touches the inbox.
	const sum = () =>
		createHash("sha256")
			.update(readFileSync(join(link, "inbox.db")))
			.digest("hex");
	const before = sum();
	await game.getByRole("button", { name: "Play one month" }).click();
	await game.getByRole("button", { name: "Decide what to do next" }).click();
	expect((await state()).game.played).toBe(1);
	expect((await state()).game.real.received).toBe(shared + 1);
	expect(sum()).toBe(before);

	for (const width of [1280, 390]) {
		await page.setViewportSize({ width, height: 844 });
		await page.waitForTimeout(500);
		expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
		if (process.env.SHOTS)
			await page.screenshot({
				path: `${process.env.SHOTS}/one-game-${width}.png`,
			});
	}
	expect(problems).toEqual([]);
});
