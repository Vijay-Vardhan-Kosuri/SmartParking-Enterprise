import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { UnauthorizedPage } from "../../src/pages/UnauthorizedPage";

describe("UnauthorizedPage", () => {
  it("renders access denied message and return link", () => {
    render(
      <MemoryRouter>
        <UnauthorizedPage />
      </MemoryRouter>
    );
    expect(screen.getByText("Access Denied")).toBeInTheDocument();
    expect(screen.getByText("Return to Sign In")).toBeInTheDocument();
  });
});
