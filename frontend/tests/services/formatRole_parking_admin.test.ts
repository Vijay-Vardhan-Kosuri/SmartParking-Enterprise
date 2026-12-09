import { describe, expect, it } from "vitest";
import { formatRoleLabel } from "../../src/utils/formatters";

describe("formatRoleLabel PARKING_ADMIN", () => {
  it("formats PARKING_ADMIN cleanly", () => {
    const formatted = formatRoleLabel("PARKING_ADMIN");
    expect(formatted.length).toBeGreaterThan(3);
    expect(formatted).not.toContain("_");
  });
});
