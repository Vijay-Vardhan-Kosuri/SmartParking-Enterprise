import { describe, expect, it } from "vitest";
import { formatCurrency, formatRoleLabel, normalizePlate } from "../../src/utils/formatters";

describe("formatters", () => {
  it("formats currency, roles, and plates", () => {
    expect(formatCurrency(25)).toBe("$25.00");
    expect(formatRoleLabel("PARKING_ADMIN")).toBe("Parking Admin");
    expect(normalizePlate(" ka 01 ab 1234 ")).toBe("KA01AB1234");
  });
});
