import { z } from "zod";

export const facilitySchema = z.object({
  name: z.string().min(3, "Facility name must be at least 3 characters"),
  code: z.string().min(2, "Facility code is required").max(32),
  address: z.string().min(5, "Address is required"),
  city: z.string().min(2, "City is required"),
  total_capacity: z.number().int().min(1).max(10000),
});

export const vehicleSchema = z.object({
  license_plate: z.string().min(4, "License plate must be at least 4 characters").max(15),
  vehicle_type: z.enum(["SEDAN", "SUV", "COMPACT", "MOTORCYCLE", "EV", "TRUCK"]),
  make: z.string().min(2, "Vehicle make is required"),
  model_name: z.string().min(1, "Vehicle model is required"),
  color: z.string().optional(),
});

export const supportTicketSchema = z.object({
  category: z.enum(["BOOKING", "PAYMENT", "FACILITY", "SECURITY", "OTHER"]),
  priority: z.enum(["LOW", "MEDIUM", "HIGH", "URGENT"]),
  subject: z.string().min(4, "Subject is required"),
  description: z.string().min(10, "Please describe the issue in detail"),
});
