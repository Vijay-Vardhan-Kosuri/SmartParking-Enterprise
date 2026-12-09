import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { SuperAdminDashboard } from "../../src/dashboards/SuperAdminDashboard";
import { adminApi, analyticsApi } from "../../src/services/endpoints";

describe("SuperAdminDashboard", () => {
  it("renders platform command center", async () => {
    vi.spyOn(analyticsApi, "overview").mockResolvedValue({
      data: { total_facilities: 3, total_slots: 120, available_slots: 90, occupied_slots: 30, utilization_percent: 25, active_reservations: 10, completed_reservations: 50, cancelled_reservations: 2, daily_revenue: 200, monthly_revenue: 4500, daily_trend: [], facility_performance: [] },
    } as any);
    vi.spyOn(adminApi, "listUsers").mockResolvedValue({ data: { results: [] } } as any);
    vi.spyOn(adminApi, "listAuditLogs").mockResolvedValue({ data: { results: [] } } as any);
    render(<SuperAdminDashboard />);
    await waitFor(() => {
      expect(screen.getByText("Platform Command Center")).toBeInTheDocument();
    });
  });
});
