import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { FinanceDashboard } from "../../src/dashboards/FinanceDashboard";
import { analyticsApi, paymentApi } from "../../src/services/endpoints";

describe("FinanceDashboard", () => {
  it("renders revenue KPIs and transactions table", async () => {
    vi.spyOn(paymentApi, "list").mockResolvedValue({
      data: { count: 0, total_pages: 1, current_page: 1, next: null, previous: null, results: [] },
    } as any);
    vi.spyOn(analyticsApi, "overview").mockResolvedValue({
      data: {
        total_facilities: 2,
        total_slots: 100,
        available_slots: 80,
        occupied_slots: 20,
        utilization_percent: 20,
        active_reservations: 5,
        completed_reservations: 10,
        cancelled_reservations: 1,
        daily_revenue: 150,
        monthly_revenue: 3200,
        daily_trend: [],
        facility_performance: [],
      },
    } as any);

    render(<FinanceDashboard />);
    await waitFor(() => {
      expect(screen.getByText("$150.00")).toBeInTheDocument();
      expect(screen.getByText("$3200.00")).toBeInTheDocument();
    });
  });
});
