import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StatusBadge } from "../../src/components/ui/StatusBadge";

describe("StatusBadge MAINTENANCE", () => {
  it("renders MAINTENANCE badge label", () => {
    render(<StatusBadge status="MAINTENANCE" />);
    expect(screen.getByText("MAINTENANCE")).toBeInTheDocument();
  });
});
