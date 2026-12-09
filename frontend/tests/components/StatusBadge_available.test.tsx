import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StatusBadge } from "../../src/components/ui/StatusBadge";

describe("StatusBadge AVAILABLE", () => {
  it("renders AVAILABLE badge label", () => {
    render(<StatusBadge status="AVAILABLE" />);
    expect(screen.getByText("AVAILABLE")).toBeInTheDocument();
  });
});
