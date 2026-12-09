import { describe, expect, it } from "vitest";
import { facilitySchema, supportTicketSchema, vehicleSchema } from "../../src/utils/schemas";

describe("Zod schemas", () => {
  it("validates vehicle and facility payloads", () => {
    expect(vehicleSchema.safeParse({ license_plate: "KA01AB1234", vehicle_type: "EV", make: "Tata", model_name: "Nexon" }).success).toBe(true);
    expect(facilitySchema.safeParse({ name: "A", code: "B", address: "1", city: "X", total_capacity: 0 }).success).toBe(false);
    expect(supportTicketSchema.safeParse({ category: "BOOKING", priority: "HIGH", subject: "Gate issue", description: "QR did not scan at gate 2" }).success).toBe(true);
  });
});
