import { expect, test } from "@playwright/test";

test.describe("Slot reservation and sandbox payment confirmation", () => {
  test("loads login entry point cleanly", async ({ page }) => {
    await page.goto("/login");
    await expect(page.getByText("SmartParking Sign In")).toBeVisible();
  });
});
