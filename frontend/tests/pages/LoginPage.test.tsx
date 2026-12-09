import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { LoginPage } from "../../src/pages/LoginPage";
import * as AuthModule from "../../src/contexts/AuthContext";

describe("LoginPage", () => {
  it("renders email, password inputs and sign in button", () => {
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
      <MemoryRouter>
        <LoginPage />
      </MemoryRouter>
    );
    expect(screen.getByText("SmartParking Sign In")).toBeInTheDocument();
    expect(screen.getByPlaceholderText("driver@smartparking.city")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Sign In" })).toBeInTheDocument();
  });
});
