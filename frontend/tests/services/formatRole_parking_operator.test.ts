import { describe, expect, it } from "vitest";
import { formatRoleLabel } from "../../src/utils/formatters";

describe("formatRoleLabel PARKING_OPERATOR", () => {
  it("formats PARKING_OPERATOR cleanly", () => {
    const formatted = formatRoleLabel("PARKING_OPERATOR");
    expect(formatted.length).toBeGreaterThan(3);
    expect(formatted).not.toContain("_");
  });
});
