import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig(({ mode }) => ({
	root: import.meta.dirname,
	base: "./",
	plugins: [react()],
	build: {
		outDir: mode === "fake" ? "dist-fake" : "dist",
		emptyOutDir: true,
		target: "es2022",
	},
}));
