import { defineConfig } from "@playwright/test";

export default defineConfig({
	testDir: "checks/web",
	use: { baseURL: "http://127.0.0.1:5199" },
	webServer: {
		command: "npx vite checks/web --host 127.0.0.1 --port 5199 --strictPort",
		url: "http://127.0.0.1:5199",
	},
});
