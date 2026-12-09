import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StatCard } from "../../src/components/ui/StatCard";

describe("StatCard", () => {
  it("renders title, value, and optional subtitle", () => {
    render(
      <StatCard
        title="Active Slots"
        value={42}
        subtitle="Across 3 hubs"
        icon={<span data-testid="icon">P</span>}
        accent="emerald"
      />
    );
    expect(screen.getByText("Active Slots")).toBeInTheDocument();
    expect(screen.getByText("42")).toBeInTheDocument();
    expect(screen.getByText("Across 3 hubs")).toBeInTheDocument();
    expect(screen.getByTestId("icon")).toBeInTheDocument();
  });
});
