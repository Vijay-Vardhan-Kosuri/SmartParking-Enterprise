import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { NotificationsPage } from "../../src/pages/NotificationsPage";
import { notificationApi } from "../../src/services/endpoints";

describe("NotificationsPage", () => {
  it("renders empty notifications state", async () => {
    vi.spyOn(notificationApi, "list").mockResolvedValue({ data: { results: [] } } as any);
    render(<NotificationsPage />);
    await waitFor(() => {
      expect(screen.getByText("No notifications yet.")).toBeInTheDocument();
    });
  });
});
