import path from "node:path";
import { fileURLToPath } from "node:url";

import { expect, test } from "@playwright/test";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const POC_BANNER = "POC — not for clinical use, synthetic data only.";
const FIXTURE = path.resolve(__dirname, "fixtures", "img_0000.png");

test.describe("⭐ FIRST POC VIEW — happy path", () => {
  test.beforeEach(async ({ page }) => {
    // The POC retains feedback retries in localStorage; clear so test
    // runs are isolated.
    await page.addInitScript(() => {
      try {
        window.localStorage.clear();
      } catch {
        /* ignore */
      }
    });
  });

  test("home shows the POC banner and a healthy backend", async ({ page }) => {
    await page.goto("/");
    await expect(page.getByText(POC_BANNER)).toBeVisible();
    await expect(page.getByTestId("health-ok")).toBeVisible();
    await expect(page.getByTestId("health-ok")).toContainText("stub");
  });

  test("upload synthetic fixture → see top-3 → submit feedback", async ({ page }) => {
    // Home → upload.
    await page.goto("/");
    await page.getByRole("link", { name: "New analysis" }).click();
    await expect(page).toHaveURL(/\/upload$/);

    // Stage the bundled fixture image.
    await page.setInputFiles('[data-testid="dropzone-input"]', FIXTURE);
    await expect(page.getByTestId("preview")).toBeVisible();
    await expect(page.getByTestId("quality-card")).toBeVisible({ timeout: 10_000 });

    // The quality gate should not block this fixture.
    await expect(page.getByTestId("blocked")).toBeHidden();

    // Run the pipeline.
    await page.getByTestId("analyze-button").click();
    await expect(page).toHaveURL(/\/result\//, { timeout: 15_000 });

    // Result page: case meta + at least one implant card + POC banner.
    await expect(page.getByTestId("case-meta")).toBeVisible();
    await expect(page.getByTestId("implant-0")).toBeVisible();
    // The banner appears in the page chrome AND inside the explanation
    // string; first() asserts the chrome banner is rendered.
    await expect(page.getByText(POC_BANNER).first()).toBeVisible();

    // Either we land on confident / review_required (top-3 visible) or
    // the explicit unknown path. Both are valid POC outcomes; the
    // happy-path assertion is that the user sees one of them.
    const hasTop3 = await page.getByTestId("prediction-1").count();
    const hasUnknown = await page.getByTestId("unknown-state").count();
    expect(hasTop3 + hasUnknown).toBeGreaterThan(0);

    // Submit "Correct" feedback.
    await page.getByTestId("feedback-correct").click();
    await expect(page.getByTestId("feedback-submitted")).toBeVisible({ timeout: 10_000 });
  });

  test("history page lists analysed cases", async ({ page }) => {
    // Drive a case through first.
    await page.goto("/upload");
    await page.setInputFiles('[data-testid="dropzone-input"]', FIXTURE);
    await expect(page.getByTestId("quality-card")).toBeVisible({ timeout: 10_000 });
    await page.getByTestId("analyze-button").click();
    await expect(page).toHaveURL(/\/result\//, { timeout: 15_000 });

    // Navigate to history directly — the link sits on the home page;
    // the result page only links back to /upload.
    await page.goto("/history");
    await expect(page.getByTestId("history-table")).toBeVisible({ timeout: 10_000 });
  });
});
