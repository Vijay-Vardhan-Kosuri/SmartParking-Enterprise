import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StatusBadge } from "../../src/components/ui/StatusBadge";

describe("StatusBadge", () => {
  it("formats underscored status into readable text", () => {
    render(<StatusBadge status="PENDING_PAYMENT" />);
    expect(screen.getByText("PENDING PAYMENT")).toBeInTheDocument();
  });

  it("renders AVAILABLE status", () => {
    render(<StatusBadge status="AVAILABLE" />);
    expect(screen.getByText("AVAILABLE")).toBeInTheDocument();
  });
});
