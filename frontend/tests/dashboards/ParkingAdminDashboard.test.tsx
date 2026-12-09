import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ParkingAdminDashboard } from "../../src/dashboards/ParkingAdminDashboard";
import { facilityApi, parkingApi } from "../../src/services/endpoints";

describe("ParkingAdminDashboard", () => {
  it("renders parking administrator workspace", async () => {
    vi.spyOn(facilityApi, "list").mockResolvedValue({ data: { results: [] } } as any);
    vi.spyOn(parkingApi, "listSlots").mockResolvedValue({ data: { results: [] } } as any);
    render(<ParkingAdminDashboard />);
    await waitFor(() => {
      expect(screen.getByText("Parking Administrator Workspace")).toBeInTheDocument();
    });
  });
});
