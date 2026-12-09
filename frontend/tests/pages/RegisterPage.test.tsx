import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { RegisterPage } from "../../src/pages/RegisterPage";
import * as AuthModule from "../../src/contexts/AuthContext";

describe("RegisterPage", () => {
  it("renders registration form fields", () => {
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
        <RegisterPage />
      </MemoryRouter>
    );
    expect(screen.getByText("Create Driver Account")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Register" })).toBeInTheDocument();
  });
});
