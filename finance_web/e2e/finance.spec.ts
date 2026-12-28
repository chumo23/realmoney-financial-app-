// Runs against the demo mode only: made-up data in a temporary folder.
import { type ChildProcess, spawn } from "node:child_process";
import { existsSync } from "node:fs";
import AxeBuilder from "@axe-core/playwright";
import { expect, type Page, test } from "@playwright/test";

const python = existsSync(".venv/Scripts/python.exe")
	? ".venv/Scripts/python.exe"
	: ".venv/bin/python";
let server: ChildProcess | undefined;

async function start(page: Page, port: number, ...more: string[]) {
	const app = spawn(python, [
		"-m",
		"finance",
		"--demo",
		"--no-browser",
		"--port",
		String(port),
		...more,
	]);
	server = app;
	const url = await new Promise<string>((resolve, reject) => {
		app.stdout?.once("data", (d) => resolve(String(d).trim()));
		app.once("exit", () => reject(new Error("the app did not start")));
	});
	await expect
		.poll(() =>
			page.request.get(url).then(
				(r) => r.status(),
				() => 0,
			),
		)
		.toBe(200);
	const problems: string[] = [];
	page.on("pageerror", (e) => problems.push(e.message));
	page.on("console", (m) => m.type() === "error" && problems.push(m.text()));
	page.on("request", (r) => {
		if (!/^(http:\/\/127\.0\.0\.1:|blob:|data:)/.test(r.url()))
			problems.push(`outside request: ${r.url()}`);
	});
	await page.goto(url);
	return problems;
}
test.afterEach(() => {
	server?.kill();
});

const accessible = async (page: Page) => {
	await page.waitForTimeout(500); // the fade-in changes contrast while it runs
	expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
};

const fits = async (page: Page, where: string) =>
	expect(
		await page.evaluate(
			() => document.documentElement.scrollWidth - innerWidth,
		),
		where,
	).toBeLessThanOrEqual(0);

test("a new user can record, correct, budget, back up, erase and restore", async ({
	page,
}) => {
	await page.addInitScript(() => {
		Reflect.deleteProperty(window, "showSaveFilePicker");
		Reflect.deleteProperty(Window.prototype, "showSaveFilePicker");
	});
	const problems = await start(page, 5321, "--empty");
	const button = (name: string | RegExp) => page.getByRole("button", { name });
	const field = (name: string) => page.getByLabel(name, { exact: true });
	const pick = (group: string, name: string) =>
		page
			.getByRole("group", { name: group, exact: true })
			.getByRole("radio", { name, exact: true })
			.check();
	const now = new Date();
	const today = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;

	await accessible(page);
	await button("Add account").click();
	await page.getByLabel("Name").fill("Bank A");
	await page.getByLabel("Balance at the start").fill("1,000");
	await page.getByLabel("Starting date").fill(today);
	await accessible(page);
	await button("Save").click();
	await expect(page.locator(".biggest")).toHaveText("RM 1,000.00");

	// By keyboard, with the date left for the person to choose
	await button("Add entry").focus();
	await page.keyboard.press("Enter");
	await expect(page.locator("input[type=date]")).toHaveValue("");
	await field("Amount").fill("12.345");
	await pick("Paid from", "Bank A");
	await pick("Category", "Food");
	await button("Today").click();
	await page.getByLabel("Note (optional)").fill("Lunch");
	await button("Save").click();
	await expect(page.getByRole("alert")).toHaveText(/such as 12.50/);
	await field("Amount").fill("12.30");
	await page.keyboard.press("Enter");
	await expect(page.locator(".biggest")).toHaveText("RM 987.70");

	await button(/Lunch/).click();
	await button("Edit").click();
	await field("Amount").fill("20");
	await button("Save").click();
	await expect(page.locator(".biggest")).toHaveText("RM 980.00");
	await button(/Lunch/).click();
	await page.getByText("Earlier versions (1)").click();
	await expect(page.getByText(/RM 12\.30/)).toBeVisible();
	await button("Record a refund").click();
	await page.getByLabel("Amount refunded").fill("5");
	await button("Today").click();
	await button("Save refund").click();
	await expect(page.locator(".biggest")).toHaveText("RM 985.00");

	await page.getByRole("link", { name: "Budgets" }).click();
	await button("Set limit for Food").click();
	await page.getByLabel("Monthly limit").fill("10");
	await button("Save").click();
	await expect(page.locator(".budget.over")).toContainText("RM 5.00 over");
	await expect(page.locator(".budget.over")).toContainText(
		"RM 15.00 spent of RM 10.00",
	);

	await page.getByRole("link", { name: "Statements" }).click();
	await expect(page.locator(".biggest")).toHaveText("−RM 15.00");
	await expect(
		page.getByRole("row", { name: "Change in all accounts" }),
	).toContainText("RM 985.00");

	await page.getByRole("link", { name: "Settings" }).click();
	await accessible(page);
	await field("Passphrase").fill("made-up words here");
	await field("Passphrase again").fill("made-up words here");
	const download = page.waitForEvent("download");
	await button("Save backup").click();
	const file = await (await download).path();
	await page.getByLabel("Type ERASE to confirm").fill("ERASE");
	await button("Erase everything").click();
	await expect(page.getByRole("status")).toHaveText("Everything was erased");
	await page.getByRole("link", { name: "Home" }).click();
	await expect(page.getByText("Start with one account")).toBeVisible();
	await page.getByRole("link", { name: "Settings" }).click();
	await page.getByLabel("Backup file").setInputFiles(file);
	await page.getByLabel("Its passphrase").fill("made-up words here");
	await page.getByLabel("Replace my current records").check();
	await button("Restore backup").click();
	await expect(page.getByRole("status")).toHaveText("Backup restored");
	await page.getByRole("link", { name: "Home" }).click();
	await expect(page.locator(".biggest")).toHaveText("RM 985.00");
	expect(problems).toEqual([]);
});

test("a typed sentence fills the form and shows what will change", async ({
	page,
}) => {
	const problems = await start(page, 5323);
	const dialog = page.getByRole("dialog");
	const chosen = (group: string, name: string) =>
		dialog
			.getByRole("group", { name: group, exact: true })
			.getByRole("radio", { name, exact: true });
	const have = page.locator(".biggest");
	const before = await have.textContent();

	await page.getByLabel("Type an entry").fill("Lunch RM12.50 e-wallet");
	await page.keyboard.press("Enter");
	await expect(dialog.getByLabel("Amount", { exact: true })).toHaveValue(
		"12.50",
	);
	await expect(chosen("Category", "Food")).toBeChecked();
	await expect(chosen("Paid from", "E-wallet")).toBeChecked();
	await expect(dialog.getByLabel("Note (optional)")).toHaveValue("Lunch");
	await accessible(page);

	// A choice made by hand stays when the sentence changes
	await chosen("Category", "Leisure").check();
	const sentence = dialog.getByLabel("Type it the way you would say it");
	await sentence.fill("Lunch 14 e-wallet");
	await expect(chosen("Category", "Leisure")).toBeChecked();
	await sentence.press("Enter");
	await expect(page.getByRole("status")).toHaveText("Lunch saved, RM 14.00");
	await expect(have).not.toHaveText(before ?? "");
	await expect(page.getByLabel("Type an entry")).toHaveValue("");

	// Moving money leaves net worth alone, apart from a fee
	await page.waitForTimeout(500); // the figure counts to its new value
	const worth = await have.textContent();
	await page.getByLabel("Type an entry").fill("top up e-wallet 50");
	await page.getByRole("button", { name: "Add entry" }).click();
	await expect(chosen("To", "E-wallet")).toBeChecked();
	await expect(dialog.getByText(/does not count as spending/)).toBeVisible();
	await accessible(page);
	if (process.env.SHOTS)
		await page.screenshot({ path: `${process.env.SHOTS}/Transfer-1280.png` });
	await dialog.getByRole("button", { name: /^Save/ }).click();
	await expect(page.getByRole("status")).toContainText("RM 50.00");
	await expect(have).toHaveText(worth ?? "");

	// The charts answer to taps, and a category leads to its entries
	await page.getByRole("button", { name: "Net worth change" }).click();
	await expect(page.locator(".bridge")).toContainText("Now");
	await accessible(page);
	await page.getByRole("button", { name: "Money flow" }).click();
	await page.locator(".flow button").first().click();
	await page.getByRole("link", { name: "See entries" }).click();
	await expect(page.locator("h1")).toHaveText("History");
	await expect(page.getByLabel("Category")).not.toHaveValue("");
	expect(problems).toEqual([]);
});

test("a bill can be planned, recorded, skipped and stopped, and a goal follows savings", async ({
	page,
}) => {
	const problems = await start(page, 5324);
	const button = (name: string | RegExp) => page.getByRole("button", { name });
	const dialog = page.getByRole("dialog");
	const status = page.getByRole("status");
	const have = page.locator(".biggest");
	const worth = await have.textContent();
	await expect(page.getByText(/after bills due this month/)).toBeVisible();

	// The demo's phone bill is a day late. Recording it takes it off the list
	await button(/^Record Phone bill/)
		.first()
		.click();
	await expect(dialog.getByLabel("Amount", { exact: true })).toHaveValue(
		"45.00",
	);
	await accessible(page);
	await dialog.getByRole("button", { name: /^Save/ }).click();
	await expect(status).toHaveText("Phone bill saved, RM 45.00");
	await expect(have).not.toHaveText(worth ?? "");
	await expect(page.locator(".dues .late")).toHaveCount(0);

	await page.getByRole("link", { name: "Plans", exact: true }).click();
	await button("Plan a payment").click();
	await dialog.getByLabel("Name").fill("Gym");
	await dialog.getByLabel("Usual amount").fill("89");
	await dialog.getByLabel("Repeats").selectOption("Every week");
	const now = new Date();
	const today = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;
	await dialog.getByLabel("Next due date").fill(today);
	await dialog.getByRole("radio", { name: "Health", exact: true }).check();
	await dialog.getByRole("radio", { name: "Bank A", exact: true }).check();
	await accessible(page);
	if (process.env.SHOTS)
		await page.screenshot({ path: `${process.env.SHOTS}/PlanForm-1280.png` });
	await dialog.getByRole("button", { name: "Save" }).click();
	await expect(status).toHaveText("Gym planned");
	const gym = page.locator(".dues li", { hasText: "Gym" });
	await expect(gym.first()).toContainText("Today");
	const count = await gym.count();
	await button(/^Skip Gym/)
		.first()
		.click();
	await expect(gym).toHaveCount(count - 1);
	await button(/^Bring back Gym/).click();
	await expect(gym).toHaveCount(count);
	await button("Edit Gym").click();
	await button("Stop this payment").click();
	await button("Stop it").click();
	await expect(gym).toHaveCount(0);

	await button("Add a goal").click();
	await dialog.getByLabel("Saving for").fill("Trip");
	await dialog.getByLabel("Target").fill("100");
	await accessible(page);
	await dialog.getByRole("button", { name: "Save" }).click();
	await expect(page.locator(".goal", { hasText: "Trip" })).toContainText("0%");
	await button("Edit goal Trip").click();
	await button("Mark as finished").click();
	await expect(page.locator(".goal", { hasText: "Trip" })).toContainText(
		"Finished on",
	);

	// An entry already recorded can start a plan
	await page.getByRole("link", { name: "History" }).click();
	await button(/Phone bill/)
		.first()
		.click();
	await button("Make it repeat").click();
	await expect(dialog.getByLabel("Name")).toHaveValue("Phone bill");
	await expect(dialog.getByLabel("Next due date")).not.toHaveValue("");
	expect(problems).toEqual([]);
});

test("the game gets a bare copy only while sharing is on", async ({ page }) => {
	const problems = await start(page, 5323);
	await page.getByRole("link", { name: "Settings", exact: true }).click();
	const card = page.locator("section", {
		has: page.getByRole("heading", { name: "Virtual economy" }),
	});
	await card.getByText("See what the game would get").click();
	await expect(card.locator("tbody tr").first()).toBeVisible();
	await expect(card).not.toContainText("Groceries");
	await accessible(page);
	await fits(page, "Virtual economy");
	const count = async () =>
		Number(
			/\((\d+) entr/.exec(
				(await card.locator("summary").textContent()) ?? "",
			)?.[1],
		);
	const thisMonth = await count();
	await card.getByLabel("Share entries from").fill("2026-01-01");
	await expect.poll(count).toBeGreaterThan(thisMonth);
	if (process.env.SHOTS)
		await card.screenshot({ path: `${process.env.SHOTS}/Link-off.png` });
	await card.getByRole("button", { name: "Share with the game" }).click();
	await expect(card).toContainText("from 1 Jan 2026 on");
	await accessible(page);
	if (process.env.SHOTS)
		await card.screenshot({ path: `${process.env.SHOTS}/Link-on.png` });
	await card.getByRole("button", { name: "Stop sharing" }).click();
	await expect(
		card.getByRole("button", { name: "Share with the game" }),
	).toBeVisible();
	await expect(card.getByLabel("Share entries from")).toHaveCount(0);
	expect(problems).toEqual([]);
});

for (const [width, port] of [
	[1280, 5322],
	[390, 5325],
])
	test(`every screen is accessible and fits a window ${width} wide`, async ({
		page,
	}) => {
		const problems = await start(page, port);

		await page.setViewportSize({ width, height: 844 });
		for (const name of [
			"Home",
			"History",
			"Statements",
			"Budgets",
			"Plans",
			"Accounts",
			"Settings",
		]) {
			await page.getByRole("link", { name, exact: true }).click();
			await expect(page.locator("h1").first()).toBeAttached();
			if (name === "Statements")
				await expect(page.getByText("Total spending")).toBeVisible();
			await accessible(page);
			await fits(page, `${name} at ${width}`);
			if (process.env.SHOTS)
				await page.screenshot({
					path: `${process.env.SHOTS}/${name}-${width}.png`,
					fullPage: true,
				});
			if (name === "Accounts") {
				await page.locator(".tiles a").first().click();
				await expect(page.locator(".trend")).toBeVisible();
				await accessible(page);
				await fits(page, `One account at ${width}`);
				await page.getByRole("button", { name: "Add entry" }).click();
				await accessible(page);
				if (process.env.SHOTS)
					await page.screenshot({
						path: `${process.env.SHOTS}/Add-${width}.png`,
					});
				await page.getByRole("button", { name: "Close", exact: true }).click();
			}
		}

		await page.getByRole("link", { name: "History" }).click();
		await page.getByLabel("Show").selectOption("year");
		await expect(page.locator("tbody tr").first()).toBeVisible();
		await accessible(page);
		await fits(page, `Year at ${width}`);
		if (process.env.SHOTS)
			await page.screenshot({ path: `${process.env.SHOTS}/Year-${width}.png` });
		expect(problems).toEqual([]);
	});
