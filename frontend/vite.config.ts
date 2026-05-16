import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "node:path";

const API_TARGET = process.env.IMPLANTIC_API_TARGET ?? "http://localhost:8000";
const DEV_PORT = Number(process.env.IMPLANTIC_DEV_PORT ?? 5173);

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: { "@": path.resolve(__dirname, "src") },
  },
  server: {
    port: DEV_PORT,
    proxy: {
      "/api": API_TARGET,
    },
  },
});
