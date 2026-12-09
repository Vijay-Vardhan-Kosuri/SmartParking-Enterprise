import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StatusBadge } from "../../src/components/ui/StatusBadge";

describe("StatusBadge DAMAGED", () => {
  it("renders DAMAGED badge label", () => {
    render(<StatusBadge status="DAMAGED" />);
    expect(screen.getByText("DAMAGED")).toBeInTheDocument();
  });
});
