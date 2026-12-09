import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { SupportPage } from "../../src/pages/SupportPage";
import { supportApi } from "../../src/services/endpoints";

describe("SupportPage", () => {
  it("renders support ticket submission form", async () => {
    vi.spyOn(supportApi, "list").mockResolvedValue({ data: { results: [] } } as any);
    render(<SupportPage />);
    await waitFor(() => {
      expect(screen.getByText("Support & Complaints")).toBeInTheDocument();
    });
  });
});
