import path from "node:path";
import { fileURLToPath } from "node:url";

import { defineConfig, devices } from "@playwright/test";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const PROJECT_ROOT = path.resolve(__dirname, "..");

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: false,
  retries: 0,
  reporter: [["list"]],
  use: {
    baseURL: "http://localhost:5173",
    trace: "retain-on-failure",
  },
  webServer: [
    {
      // Backend points at the e2e fixture set so the stub
      // InferenceSource recognises the uploaded image by content hash and
      // returns a high-confidence prediction.
      command: ".venv/bin/uvicorn app.main:app --port 8000 --host 127.0.0.1",
      cwd: path.resolve(__dirname, "..", "backend"),
      url: "http://127.0.0.1:8000/api/health",
      reuseExistingServer: !process.env.CI,
      timeout: 60_000,
      env: {
        IMPLANTIC_FIXTURES_MANIFEST_PATH: path.join(
          __dirname,
          "e2e",
          "fixtures",
          "labels.json",
        ),
        IMPLANTIC_FIXTURES_DIR: path.join(__dirname, "e2e", "fixtures"),
        // Per-run SQLite file so the e2e suite never collides with manual usage.
        IMPLANTIC_DATABASE_URL: `sqlite:///${path.join(PROJECT_ROOT, "backend", "poc-e2e.db")}`,
        PYTHONPATH: path.join(PROJECT_ROOT, "ml"),
      },
    },
    {
      command: "npm run dev -- --port 5173 --strictPort",
      cwd: __dirname,
      url: "http://localhost:5173",
      reuseExistingServer: !process.env.CI,
      timeout: 60_000,
    },
  ],
  projects: [
    {
      name: "chromium",
      use: { ...devices["Desktop Chrome"] },
    },
  ],
});
