import { expect, test } from "@playwright/test";

test.describe("Finance Manager transaction reconciliation and refund", () => {
  test("loads login entry point cleanly", async ({ page }) => {
    await page.goto("/login");
    await expect(page.getByText("SmartParking Sign In")).toBeVisible();
  });
});
