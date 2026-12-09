import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { CustomerDashboard } from "../../src/dashboards/CustomerDashboard";
import { facilityApi, reservationApi, vehicleApi } from "../../src/services/endpoints";

describe("CustomerDashboard", () => {
  it("renders driver portal KPIs", async () => {
    vi.spyOn(facilityApi, "list").mockResolvedValue({ data: { results: [] } } as any);
    vi.spyOn(reservationApi, "list").mockResolvedValue({ data: { results: [] } } as any);
    vi.spyOn(vehicleApi, "list").mockResolvedValue({ data: { results: [] } } as any);
    render(<CustomerDashboard />);
    await waitFor(() => {
      expect(screen.getByText("Driver Portal")).toBeInTheDocument();
    });
  });
});
