import { describe, expect, it } from "vitest";
import { formatRoleLabel } from "../../src/utils/formatters";

describe("formatRoleLabel SECURITY_OFFICER", () => {
  it("formats SECURITY_OFFICER cleanly", () => {
    const formatted = formatRoleLabel("SECURITY_OFFICER");
    expect(formatted.length).toBeGreaterThan(3);
    expect(formatted).not.toContain("_");
  });
});
