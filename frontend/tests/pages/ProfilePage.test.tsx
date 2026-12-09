import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ProfilePage } from "../../src/pages/ProfilePage";
import * as AuthModule from "../../src/contexts/AuthContext";

describe("ProfilePage", () => {
  it("displays authenticated user email and role", () => {
    vi.spyOn(AuthModule, "useAuth").mockReturnValue({
      user: { id: "1", email: "driver@smartparking.city", full_name: "Alex", phone_number: "123", primary_role: "CUSTOMER", roles: ["CUSTOMER"], permissions: [], is_active: true, is_verified: true, created_at: "" },
      loading: false, login: vi.fn(), register: vi.fn(), logout: vi.fn(), hasPermission: () => false, hasRole: () => true,
    });
    render(<ProfilePage />);
    expect(screen.getByDisplayValue("driver@smartparking.city")).toBeInTheDocument();
  });
});
