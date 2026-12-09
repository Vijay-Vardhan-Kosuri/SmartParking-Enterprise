import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { ProtectedRoute } from "../../src/components/ProtectedRoute";
import * as AuthModule from "../../src/contexts/AuthContext";

describe("ProtectedRoute", () => {
  it("redirects unauthenticated user to /login", () => {
    vi.spyOn(AuthModule, "useAuth").mockReturnValue({
      user: null,
      loading: false,
      login: vi.fn(),
      register: vi.fn(),
      logout: vi.fn(),
      hasPermission: () => false,
      hasRole: () => false,
    });

    render(
      <MemoryRouter initialEntries={["/secret"]}>
        <Routes>
          <Route
            path="/secret"
            element={
              <ProtectedRoute>
                <div>Secret Content</div>
              </ProtectedRoute>
            }
          />
          <Route path="/login" element={<div>Login Screen</div>} />
        </Routes>
      </MemoryRouter>
    );
    expect(screen.getByText("Login Screen")).toBeInTheDocument();
  });

  it("redirects unauthorized role to /unauthorized", () => {
    vi.spyOn(AuthModule, "useAuth").mockReturnValue({
      user: {
        id: "1",
        email: "driver@smartparking.city",
        full_name: "Driver",
        phone_number: "",
        primary_role: "CUSTOMER",
        roles: ["CUSTOMER"],
        permissions: ["reservations.view"],
        is_active: true,
        is_verified: true,
        created_at: "",
      },
      loading: false,
      login: vi.fn(),
      register: vi.fn(),
      logout: vi.fn(),
      hasPermission: () => false,
      hasRole: (roles) => roles.includes("CUSTOMER"),
    });

    render(
      <MemoryRouter initialEntries={["/admin"]}>
        <Routes>
          <Route
            path="/admin"
            element={
              <ProtectedRoute allowedRoles={["SUPER_ADMIN"]}>
                <div>Admin Panel</div>
              </ProtectedRoute>
            }
          />
          <Route path="/unauthorized" element={<div>Access Denied</div>} />
        </Routes>
      </MemoryRouter>
    );
    expect(screen.getByText("Access Denied")).toBeInTheDocument();
  });
});
