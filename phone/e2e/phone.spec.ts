// The real PC app with made-up data, and the phone's screens in a phone-sized browser window.
import { type ChildProcess, spawn } from "node:child_process";
import { existsSync } from "node:fs";
import AxeBuilder from "@axe-core/playwright";
import {
	type Browser,
	devices,
	expect,
	type Page,
	test,
} from "@playwright/test";
import { preview, type PreviewServer } from "vite";

const python = existsSync(".venv/Scripts/python.exe")
	? ".venv/Scripts/python.exe"
	: ".venv/bin/python";
const servers: ChildProcess[] = [];
let screens: PreviewServer;

test.beforeAll(async () => {
	screens = await preview({
		configFile: "phone/vite.config.mts",
		mode: "fake",
		logLevel: "error",
		preview: { host: "127.0.0.1", port: 5290, strictPort: true },
	});
});
test.afterAll(() => screens.close());
test.afterEach(() => {
	for (const s of servers.splice(0)) s.kill();
});

async function startPc(browser: Browser, port: number, ...more: string[]) {
	const app = spawn(python, [
		"-m",
		"finance",
		"--demo",
		"--no-browser",
		"--port",
		String(port),
		...more,
	]);
	servers.push(app);
	const url = await new Promise<string>((resolve, reject) => {
		app.stdout?.once("data", (d) => resolve(String(d).trim()));
		app.once("exit", () => reject(new Error("the app did not start")));
	});
	const page = await browser.newPage();
	await expect
		.poll(() =>
			page.request.get(url).then(
				(r) => r.status(),
				() => 0,
			),
		)
		.toBe(200);
	await page.goto(url);
	return page;
}

interface Wifi {
	on: boolean;
	loseAnswers: number;
}
type Hands = {
	phone: Record<string, unknown> & {
		link: (l: string) => void;
		away: () => void;
		back: () => void;
	};
};

async function startPhone(browser: Browser, wifi: Wifi) {
	const context = await browser.newContext({
		...devices["Pixel 7"],
		channel: undefined,
	} as object);
	const page = await context.newPage();
	const problems: string[] = [];
	page.on("pageerror", (e) => problems.push(e.message));
	await page.exposeFunction("wifi", async (url: string, body: string) => {
		if (!wifi.on) throw new Error("no answer");
		const answer = await fetch(url, {
			method: "POST",
			body,
			headers: { "Content-Type": "text/plain" },
		});
		const text = await answer.text();
		if (wifi.loseAnswers-- > 0) throw new Error("lost");
		return { status: answer.status, text };
	});
	await page.addInitScript(() => {
		const w = window as unknown as Hands & { wifi: unknown };
		w.phone = { post: w.wifi } as Hands["phone"];
	});
	await page.goto("http://127.0.0.1:5290/");
	return { page, problems };
}
const scan = (page: Page, link: string) =>
	page.evaluate((l) => (window as unknown as Hands).phone.link(l), link);

async function offer(pc: Page): Promise<string> {
	await pc.goto(`${pc.url().split("#")[0]}#settings`);
	await pc.getByRole("button", { name: "Pair a phone" }).click();
	await expect(pc.getByRole("img", { name: "Code to scan" })).toBeVisible();
	return pc.evaluate(async () => {
		const token = sessionStorage.getItem("session-token") ?? "";
		const r = await fetch("/api/phone", {
			headers: { "X-Session-Token": token },
		});
		return (await r.json()).offer.link;
	});
}
async function pairUp(pc: Page, phone: Page) {
	await scan(phone, await offer(pc));
	const number = phone.locator(".biggest");
	await expect(number).toHaveText(/^\d{3} \d{3}$/);
	await expect(pc.locator("section .biggest")).toHaveText(
		(await number.textContent()) ?? "",
	);
	await pc.getByRole("button", { name: "The numbers match" }).click();
}
const syncNow = async (phone: Page) => {
	await phone.locator("nav").getByRole("link", { name: "Settings" }).click();
	await phone.getByRole("button", { name: "Sync now" }).click();
};
async function addEntry(page: Page, words: string) {
	await page.getByLabel("Type an entry").fill(words);
	await page.getByRole("button", { name: "Add entry" }).click();
	await page.getByRole("dialog").getByRole("button", { name: "Save" }).click();
	await expect(page.getByRole("dialog")).toHaveCount(0);
}
const home = (page: Page) =>
	page.locator("nav").getByRole("link", { name: "Home" }).click();
const fits = async (page: Page, where: string) =>
	expect(
		await page.evaluate(
			() => document.documentElement.scrollWidth - innerWidth,
		),
		where,
	).toBeLessThanOrEqual(0);

test("pair, add on both sides, sync, and remove", async ({ browser }) => {
	test.setTimeout(90_000);
	const wifi = { on: true, loseAnswers: 0 };
	const pc = await startPc(browser, 5310);
	const { page: phone, problems } = await startPhone(browser, wifi);
	await expect(phone.getByText("Your records come from your PC")).toBeVisible();
	await pairUp(pc, phone);
	await expect(phone.getByText(/^Synced/)).toBeVisible();

	for (const screen of [
		"Home",
		"History",
		"Statements",
		"Budgets",
		"Plans",
		"Accounts",
		"Settings",
	]) {
		await phone.locator("nav").getByRole("link", { name: screen }).click();
		await phone.waitForTimeout(500);
		await fits(phone, screen);
		if (process.env.SHOTS)
			await phone.screenshot({ path: `${process.env.SHOTS}/${screen}.png` });
		expect(
			(await new AxeBuilder({ page: phone }).analyze()).violations,
			screen,
		).toEqual([]);
	}

	wifi.on = false; // out of the house
	await home(phone);
	await addEntry(phone, "Lunch kopi 4.70 e-wallet");
	await expect(phone.getByText(/1 to send/)).toBeVisible();
	await home(pc);
	await addEntry(pc, "Lunch roti 3.30 e-wallet");
	await syncNow(phone);
	await expect(phone.getByRole("alert")).toContainText(
		"Could not reach your PC",
	);

	wifi.on = true;
	wifi.loseAnswers = 1; // the PC takes the changes, the phone never hears back
	await phone.getByRole("button", { name: "Sync now" }).click();
	await expect(phone.getByRole("alert")).toContainText(
		"Could not reach your PC",
	);
	await phone.getByRole("button", { name: "Sync now" }).click();
	await expect(phone.getByRole("alert")).toHaveCount(0);
	for (const page of [pc, phone]) {
		await page.locator("nav").getByRole("link", { name: "History" }).click();
		await expect(page.getByText("Lunch kopi")).toHaveCount(1, {
			timeout: 15_000,
		});
		await expect(page.getByText("Lunch roti")).toHaveCount(1);
	}

	await pc.locator("nav").getByRole("link", { name: "Settings" }).click();
	await pc.getByRole("button", { name: "Remove this phone" }).click();
	await pc.getByRole("button", { name: "Remove this phone" }).click();
	await syncNow(phone);
	// With no phone paired the PC closes its door, so the phone cannot tell this from being away.
	await expect(phone.getByRole("alert")).toContainText(
		"If you removed this phone there",
	);
	await phone.locator("nav").getByRole("link", { name: "History" }).click();
	await expect(phone.getByText("Lunch kopi")).toHaveCount(1);

	// The same two again: they share a past, so both choices are offered.
	await pairUp(pc, phone);
	await expect(
		phone.getByRole("button", { name: "Use the PC's records only" }),
	).toBeVisible();
	await phone.getByRole("button", { name: "Combine both copies" }).click();
	await expect(phone.getByText(/^Synced/)).toBeVisible();
	expect(problems).toEqual([]);
});

test("a phone fills a new PC and is not mixed with another person's records", async ({
	browser,
}) => {
	test.setTimeout(90_000);
	const wifi = { on: true, loseAnswers: 0 };
	const first = await startPc(browser, 5320);
	const { page: phone } = await startPhone(browser, wifi);
	await pairUp(first, phone);
	await addEntry(phone, "Lunch kopi 4.70 e-wallet");

	const empty = await startPc(browser, 5330, "--empty");
	await pairUp(empty, phone);
	await expect(
		phone.getByRole("button", { name: "Combine both copies" }),
	).toHaveCount(0);
	await phone
		.getByRole("button", { name: "Copy this phone's records to the PC" })
		.click();
	await expect(phone.getByText(/^Synced/)).toBeVisible();
	await empty.locator("nav").getByRole("link", { name: "History" }).click();
	await expect(empty.getByText("Lunch kopi")).toHaveCount(1, {
		timeout: 15_000,
	});

	const other = await startPc(browser, 5340);
	await pairUp(other, phone);
	await expect(
		phone.getByRole("button", { name: "Use the PC's records only" }),
	).toBeVisible();
	await expect(
		phone.getByRole("button", { name: "Combine both copies" }),
	).toHaveCount(0);
	await phone
		.getByRole("button", { name: "Use the PC's records only" })
		.click();
	await expect(phone.getByText(/^Synced/)).toBeVisible();
	await phone.locator("nav").getByRole("link", { name: "History" }).click();
	await expect(phone.getByText("Lunch kopi")).toHaveCount(0);
});

test("the phone locks after a minute away, and needs a screen lock", async ({
	browser,
}) => {
	const { page } = await startPhone(browser, { on: false, loseAnswers: 0 });
	await expect(page.getByText("Your records come from your PC")).toBeVisible();
	const away = (ms: number) =>
		page.evaluate((gone) => {
			const { phone } = window as unknown as Hands;
			const real = Date.now;
			phone.refuse = true;
			phone.away();
			Date.now = () => real() + gone;
			phone.back();
			Date.now = real;
		}, ms);
	await away(30_000);
	await expect(page.getByText("Your records come from your PC")).toBeVisible();
	await away(61_000);
	await expect(page.getByRole("button", { name: "Unlock" })).toBeVisible();
	await expect(page.getByText("Your records come from your PC")).toHaveCount(0);
	await page.evaluate(() => {
		(window as unknown as Hands).phone.noLock = true;
	});
	await page.getByRole("button", { name: "Unlock" }).click();
	await expect(page.getByRole("alert")).toContainText("no screen lock");
});
