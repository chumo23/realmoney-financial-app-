import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

test("blank Phaser scene starts and the page is accessible", async ({
	page,
}) => {
	const errors: string[] = [];
	page.on("pageerror", (e) => errors.push(e.message));
	await page.goto("/");
	await expect(page.locator("body")).toHaveAttribute("data-scene", "ready");
	await expect(page.locator("canvas")).toBeVisible();
	expect(errors).toEqual([]);
	expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
});
