import { describe, expect, it } from "vitest";
import { formatRoleLabel } from "../../src/utils/formatters";

describe("formatRoleLabel CUSTOMER", () => {
  it("formats CUSTOMER cleanly", () => {
    const formatted = formatRoleLabel("CUSTOMER");
    expect(formatted.length).toBeGreaterThan(3);
    expect(formatted).not.toContain("_");
  });
});
