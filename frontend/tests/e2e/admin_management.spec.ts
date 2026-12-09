import { expect, test } from "@playwright/test";

test.describe("Super Admin user and facility management", () => {
  test("loads login entry point cleanly", async ({ page }) => {
    await page.goto("/login");
    await expect(page.getByText("SmartParking Sign In")).toBeVisible();
  });
});
