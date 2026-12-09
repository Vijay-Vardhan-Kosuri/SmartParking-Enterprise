import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { VehiclesPage } from "../../src/pages/VehiclesPage";
import { vehicleApi } from "../../src/services/endpoints";

describe("VehiclesPage", () => {
  it("renders vehicle registration form", async () => {
    vi.spyOn(vehicleApi, "list").mockResolvedValue({ data: { results: [] } } as any);
    render(<VehiclesPage />);
    await waitFor(() => {
      expect(screen.getByText("My Vehicles")).toBeInTheDocument();
    });
  });
});
