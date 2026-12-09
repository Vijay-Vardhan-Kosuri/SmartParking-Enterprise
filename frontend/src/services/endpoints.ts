import { apiClient } from "./api";
import type {
  AnalyticsOverview,
  AuditLogItem,
  NotificationItem,
  PaginatedResponse,
  ParkingFacility,
  ParkingSession,
  ParkingSlot,
  ParkingZone,
  Payment,
  Reservation,
  SupportTicket,
  User,
  Vehicle,
} from "../types";

export const facilityApi = {
  list: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<ParkingFacility>>("/facilities/locations/", { params }),
  create: (data: Partial<ParkingFacility>) =>
    apiClient.post<ParkingFacility>("/facilities/locations/", data),
  update: (id: string, data: Partial<ParkingFacility>) =>
    apiClient.patch<ParkingFacility>(`/facilities/locations/${id}/`, data),
};

export const parkingApi = {
  listZones: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<ParkingZone>>("/parking/zones/", { params }),
  createZone: (data: Partial<ParkingZone>) =>
    apiClient.post<ParkingZone>("/parking/zones/", data),
  listSlots: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<ParkingSlot>>("/parking/slots/", { params }),
  updateSlotStatus: (id: string, status: string) =>
    apiClient.post<ParkingSlot>(`/parking/slots/${id}/update-status/`, { status }),
  bulkGenerateSlots: (data: {
    facility: string;
    zone: string;
    prefix: string;
    count: number;
    slot_type: string;
  }) => apiClient.post("/parking/slots/bulk-generate/", data),
};

export const vehicleApi = {
  list: () => apiClient.get<PaginatedResponse<Vehicle>>("/vehicles/"),
  create: (data: Partial<Vehicle>) => apiClient.post<Vehicle>("/vehicles/", data),
  remove: (id: string) => apiClient.delete(`/vehicles/${id}/`),
};

export const reservationApi = {
  list: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<Reservation>>("/reservations/", { params }),
  create: (data: {
    slot: string;
    vehicle?: string | null;
    start_time: string;
    end_time: string;
    notes?: string;
  }) => apiClient.post<Reservation>("/reservations/", data),
  cancel: (id: string, reason?: string) =>
    apiClient.post<Reservation>(`/reservations/${id}/cancel/`, { reason }),
  extend: (id: string, extra_minutes: number) =>
    apiClient.post<Reservation>(`/reservations/${id}/extend/`, { extra_minutes }),
  getQrCode: (id: string) =>
    apiClient.get<{ booking_reference: string; qr_token: string; qr_image_base64: string }>(
      `/reservations/${id}/qr-code/`
    ),
  availableSlots: (params: Record<string, string>) =>
    apiClient.get<ParkingSlot[]>("/reservations/available-slots/", { params }),
};

export const paymentApi = {
  list: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<Payment>>("/payments/transactions/", { params }),
  pay: (data: {
    reservation: string;
    payment_method?: string;
    card_last4?: string;
    simulate_failure?: boolean;
  }) => apiClient.post<Payment>("/payments/transactions/pay/", data),
  refund: (id: string, amount: string, reason: string) =>
    apiClient.post(`/payments/transactions/${id}/refund/`, { amount, reason }),
  reconcile: (id: string) =>
    apiClient.post<Payment>(`/payments/transactions/${id}/reconcile/`),
};

export const sessionApi = {
  list: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<ParkingSession>>("/sessions/records/", { params }),
  verifyQr: (qr_token: string, scan_type: "ENTRY" | "EXIT" = "ENTRY") =>
    apiClient.post<{ valid: boolean; message: string; reservation: Reservation | null }>(
      "/sessions/records/verify-qr/",
      { qr_token, scan_type }
    ),
  checkIn: (reservation: string, vehicle_plate: string) =>
    apiClient.post<ParkingSession>("/sessions/records/check-in/", { reservation, vehicle_plate }),
  checkOut: (id: string) =>
    apiClient.post<ParkingSession>(`/sessions/records/${id}/check-out/`),
  flag: (id: string, reason: string) =>
    apiClient.post<ParkingSession>(`/sessions/records/${id}/flag/`, { reason }),
};

export const analyticsApi = {
  overview: () => apiClient.get<AnalyticsOverview>("/analytics/overview/"),
};

export const adminApi = {
  listUsers: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<User>>("/auth/users/", { params }),
  createUser: (data: Partial<User> & { password?: string }) =>
    apiClient.post<User>("/auth/users/", data),
  activateUser: (id: string) => apiClient.post<User>(`/auth/users/${id}/activate/`),
  deactivateUser: (id: string) => apiClient.post<User>(`/auth/users/${id}/deactivate/`),
  listAuditLogs: (params?: Record<string, string>) =>
    apiClient.get<PaginatedResponse<AuditLogItem>>("/audit/logs/", { params }),
};

export const notificationApi = {
  list: () => apiClient.get<PaginatedResponse<NotificationItem>>("/notifications/"),
  markRead: (id: string) => apiClient.post(`/notifications/${id}/mark-read/`),
  markAllRead: () => apiClient.post("/notifications/mark-all-read/"),
};

export const supportApi = {
  list: () => apiClient.get<PaginatedResponse<SupportTicket>>("/support/tickets/"),
  create: (data: { category: string; priority: string; subject: string; description: string }) =>
    apiClient.post<SupportTicket>("/support/tickets/", data),
  respond: (id: string, admin_response: string, status: string) =>
    apiClient.post<SupportTicket>(`/support/tickets/${id}/respond/`, { admin_response, status }),
};
