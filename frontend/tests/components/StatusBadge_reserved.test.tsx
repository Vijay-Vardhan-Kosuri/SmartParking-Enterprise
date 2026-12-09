import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StatusBadge } from "../../src/components/ui/StatusBadge";

describe("StatusBadge RESERVED", () => {
  it("renders RESERVED badge label", () => {
    render(<StatusBadge status="RESERVED" />);
    expect(screen.getByText("RESERVED")).toBeInTheDocument();
  });
});
