import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { DataTable, type Column } from "../../src/components/ui/DataTable";

interface Row {
  id: string;
  name: string;
}

const columns: Column<Row>[] = [
  { key: "id", header: "ID", render: (r) => r.id },
  { key: "name", header: "Name", render: (r) => r.name },
];

describe("DataTable", () => {
  it("filters rows via search input and paginates", () => {
    const rows: Row[] = Array.from({ length: 12 }, (_, idx) => ({
      id: `R-${idx + 1}`,
      name: idx === 0 ? "Alpha Hub" : `Facility ${idx + 1}`,
    }));

    render(
      <DataTable
        data={rows}
        columns={columns}
        searchPlaceholder="Search hubs..."
        searchFilter={(r, q) => r.name.toLowerCase().includes(q)}
        pageSize={5}
      />
    );

    expect(screen.getByText("Alpha Hub")).toBeInTheDocument();
    expect(screen.getByText("Page 1 of 3 (12 total)")).toBeInTheDocument();

    fireEvent.change(screen.getByPlaceholderText("Search hubs..."), {
      target: { value: "alpha" },
    });
    expect(screen.getByText("Alpha Hub")).toBeInTheDocument();
    expect(screen.queryByText("Facility 2")).not.toBeInTheDocument();
  });

  it("renders empty message when no data", () => {
    render(<DataTable data={[]} columns={columns} emptyMessage="Nothing here" />);
    expect(screen.getByText("Nothing here")).toBeInTheDocument();
  });
});
