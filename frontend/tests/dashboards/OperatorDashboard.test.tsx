import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { OperatorDashboard } from "../../src/dashboards/OperatorDashboard";
import { parkingApi, sessionApi } from "../../src/services/endpoints";

describe("OperatorDashboard", () => {
  it("loads slots and active sessions", async () => {
    vi.spyOn(parkingApi, "listSlots").mockResolvedValue({
      data: {
        count: 1,
        total_pages: 1,
        current_page: 1,
        next: null,
        previous: null,
        results: [
          {
            id: "s1",
            facility: "f1",
            facility_name: "Central Hub",
            zone: "z1",
            zone_name: "Level 1",
            slot_code: "L1-001",
            slot_type: "STANDARD",
            status: "AVAILABLE",
            has_ev_charger: false,
            is_covered: true,
            is_active: true,
            notes: "",
          },
        ],
      },
    } as any);
    vi.spyOn(sessionApi, "list").mockResolvedValue({
      data: { count: 0, total_pages: 1, current_page: 1, next: null, previous: null, results: [] },
    } as any);

    render(<OperatorDashboard />);
    await waitFor(() => {
      expect(screen.getByText("L1-001")).toBeInTheDocument();
    });
  });
});
