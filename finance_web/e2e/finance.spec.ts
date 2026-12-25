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
	await page.waitForTimeout(250); // the fade-in changes contrast while it runs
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
	await field("Paid from").selectOption({ label: "Bank A" });
	await field("Category").selectOption({ label: "Food" });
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
	await expect(page.locator(".budget.over")).toContainText(
		"RM 5.00 over RM 10.00",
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

test("every screen is accessible and fits a narrow window", async ({
	page,
}) => {
	const problems = await start(page, 5322);
	for (const width of [1280, 390]) {
		await page.setViewportSize({ width, height: 844 });
		for (const name of [
			"Home",
			"History",
			"Statements",
			"Budgets",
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
		}
	}
	await page.getByRole("link", { name: "History" }).click();
	await page.getByLabel("Show").selectOption("year");
	await expect(page.locator("tbody tr").first()).toBeVisible();
	await accessible(page);
	await fits(page, "Year at 390");
	if (process.env.SHOTS)
		await page.screenshot({ path: `${process.env.SHOTS}/Year-390.png` });
	expect(problems).toEqual([]);
});
