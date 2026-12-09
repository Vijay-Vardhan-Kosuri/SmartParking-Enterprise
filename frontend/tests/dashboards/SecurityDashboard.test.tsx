import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { SecurityDashboard } from "../../src/dashboards/SecurityDashboard";
import { sessionApi } from "../../src/services/endpoints";

describe("SecurityDashboard", () => {
  it("renders QR gate scanner and session summary", async () => {
    vi.spyOn(sessionApi, "list").mockResolvedValue({
      data: { count: 0, total_pages: 1, current_page: 1, next: null, previous: null, results: [] },
    } as any);

    render(<SecurityDashboard />);
    await waitFor(() => {
      expect(screen.getByText("QR Gate Scanner")).toBeInTheDocument();
    });
  });
});
