import { expect, test } from "@playwright/test";

test.describe("Security officer QR verification and check-in/out", () => {
  test("loads login entry point cleanly", async ({ page }) => {
    await page.goto("/login");
    await expect(page.getByText("SmartParking Sign In")).toBeVisible();
  });
});
