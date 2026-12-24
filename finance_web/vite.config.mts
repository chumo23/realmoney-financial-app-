import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
	root: "finance_web",
	plugins: [react()],
	build: { outDir: "dist", emptyOutDir: true, assetsInlineLimit: 0 },
});
