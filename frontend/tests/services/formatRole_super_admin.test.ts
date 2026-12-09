import { describe, expect, it } from "vitest";
import { formatRoleLabel } from "../../src/utils/formatters";

describe("formatRoleLabel SUPER_ADMIN", () => {
  it("formats SUPER_ADMIN cleanly", () => {
    const formatted = formatRoleLabel("SUPER_ADMIN");
    expect(formatted.length).toBeGreaterThan(3);
    expect(formatted).not.toContain("_");
  });
});
