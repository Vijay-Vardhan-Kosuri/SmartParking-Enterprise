export type RoleCode =
  | "SUPER_ADMIN"
  | "PARKING_ADMIN"
  | "PARKING_OPERATOR"
  | "CUSTOMER"
  | "SECURITY_OFFICER"
  | "FINANCE_MANAGER";

export interface User {
  id: string;
  email: string;
  full_name: string;
  phone_number: string;
  primary_role: RoleCode;
  roles: string[];
  permissions: string[];
  is_active: boolean;
  is_verified: boolean;
  avatar_url?: string;
  created_at: string;
}

export interface PaginatedResponse<T> {
  count: number;
  total_pages: number;
  current_page: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface ParkingFacility {
  id: string;
  name: string;
  code: string;
  description: string;
  address: string;
  city: string;
  state: string;
  postal_code: string;
  country: string;
  latitude: string | null;
  longitude: string | null;
  total_capacity: number;
  total_slots_count: number;
  available_slots_count: number;
  amenities: string[];
  accessibility_features: string[];
  image_url: string;
  is_active: boolean;
  is_24_hours: boolean;
  contact_phone: string;
  contact_email: string;
  created_at: string;
}

export interface ParkingZone {
  id: string;
  facility: string;
  facility_name: string;
  name: string;
  code: string;
  floor_level: number;
  description: string;
  is_active: boolean;
  slot_count: number;
}

export type SlotType = "STANDARD" | "COMPACT" | "MOTORCYCLE" | "EV" | "ACCESSIBLE" | "PREMIUM";
export type SlotStatus = "AVAILABLE" | "RESERVED" | "OCCUPIED" | "MAINTENANCE" | "DAMAGED";

export interface ParkingSlot {
  id: string;
  facility: string;
  facility_name: string;
  zone: string;
  zone_name: string;
  slot_code: string;
  slot_type: SlotType;
  status: SlotStatus;
  has_ev_charger: boolean;
  is_covered: boolean;
  is_active: boolean;
  notes: string;
}

export interface Vehicle {
  id: string;
  owner: string;
  license_plate: string;
  vehicle_type: string;
  make: string;
  model_name: string;
  color: string;
  is_ev: boolean;
  is_verified: boolean;
  is_default: boolean;
}

export interface Reservation {
  id: string;
  booking_reference: string;
  user: string;
  user_email: string;
  facility: string;
  facility_name: string;
  slot: string;
  slot_code: string;
  slot_type: SlotType;
  vehicle: string | null;
  vehicle_plate: string | null;
  start_time: string;
  end_time: string;
  status: "PENDING_PAYMENT" | "CONFIRMED" | "ACTIVE" | "COMPLETED" | "CANCELLED" | "EXPIRED";
  total_amount: string;
  currency: string;
  qr_token: string;
  cancellation_reason: string;
  created_at: string;
}

export interface Payment {
  id: string;
  transaction_reference: string;
  reservation: string;
  booking_reference: string;
  user: string;
  user_email: string;
  amount: string;
  currency: string;
  payment_method: string;
  status: "PENDING" | "SUCCEEDED" | "FAILED" | "REFUNDED" | "PARTIALLY_REFUNDED";
  provider: string;
  card_last4: string;
  is_reconciled: boolean;
  paid_at: string | null;
  created_at: string;
}

export interface ParkingSession {
  id: string;
  reservation: string;
  booking_reference: string;
  facility: string;
  facility_name: string;
  slot: string;
  slot_code: string;
  entry_time: string;
  exit_time: string | null;
  vehicle_plate_observed: string;
  status: "ACTIVE" | "COMPLETED" | "OVERSTAY" | "FLAGGED";
  late_minutes: number;
  overtime_fee: string;
  flagged_reason: string;
}

export interface NotificationItem {
  id: string;
  title: string;
  message: string;
  category: string;
  channel: string;
  is_read: boolean;
  created_at: string;
}

export interface AnalyticsOverview {
  total_facilities: number;
  total_slots: number;
  available_slots: number;
  occupied_slots: number;
  utilization_percent: number;
  active_reservations: number;
  completed_reservations: number;
  cancelled_reservations: number;
  daily_revenue: number;
  monthly_revenue: number;
  daily_trend: Array<{ date: string; revenue: number; transactions: number }>;
  facility_performance: Array<{
    id: string;
    name: string;
    code: string;
    city: string;
    slot_count: number;
    reservation_count: number;
  }>;
}

export interface AuditLogItem {
  id: string;
  actor_email: string;
  action: string;
  resource_type: string;
  resource_id: string;
  severity: "INFO" | "WARNING" | "CRITICAL";
  ip_address: string | null;
  details: Record<string, unknown>;
  created_at: string;
}

export interface SupportTicket {
  id: string;
  ticket_number: string;
  user_email: string;
  facility_name?: string;
  category: string;
  priority: string;
  status: string;
  subject: string;
  description: string;
  admin_response: string;
  created_at: string;
}
