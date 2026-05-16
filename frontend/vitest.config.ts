import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";
import path from "node:path";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: { "@": path.resolve(__dirname, "src") },
  },
  test: {
    environment: "happy-dom",
    globals: true,
    setupFiles: ["./src/test-setup.ts"],
    // Playwright owns e2e/; exclude from vitest so it doesn't try to
    // load @playwright/test in the jsdom-ish environment.
    exclude: ["node_modules", "dist", "e2e/**"],
  },
});
