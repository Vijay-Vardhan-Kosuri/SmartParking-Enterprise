import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StatusBadge } from "../../src/components/ui/StatusBadge";

describe("StatusBadge OCCUPIED", () => {
  it("renders OCCUPIED badge label", () => {
    render(<StatusBadge status="OCCUPIED" />);
    expect(screen.getByText("OCCUPIED")).toBeInTheDocument();
  });
});
