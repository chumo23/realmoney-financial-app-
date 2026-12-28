import { defineConfig } from "@playwright/test";

export default defineConfig({
	workers: 1,
	projects: [
		{
			name: "setup",
			testDir: "checks/web",
			use: { baseURL: "http://127.0.0.1:5199" },
		},
		{ name: "finance", testDir: "finance_web/e2e" },
		{ name: "phone", testDir: "phone/e2e" },
	],
	webServer: {
		command: "npx vite checks/web --host 127.0.0.1 --port 5199 --strictPort",
		url: "http://127.0.0.1:5199",
	},
});
