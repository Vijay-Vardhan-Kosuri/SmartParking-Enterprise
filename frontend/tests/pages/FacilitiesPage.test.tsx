import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { FacilitiesPage } from "../../src/pages/FacilitiesPage";
import { facilityApi } from "../../src/services/endpoints";
import * as AuthModule from "../../src/contexts/AuthContext";

describe("FacilitiesPage", () => {
  it("renders parking facilities list", async () => {
    vi.spyOn(AuthModule, "useAuth").mockReturnValue({ user: null, loading: false, login: vi.fn(), register: vi.fn(), logout: vi.fn(), hasPermission: () => false, hasRole: () => false });
    vi.spyOn(facilityApi, "list").mockResolvedValue({ data: { results: [] } } as any);
    render(<FacilitiesPage />);
    await waitFor(() => {
      expect(screen.getByText("Parking Facilities")).toBeInTheDocument();
    });
  });
});
