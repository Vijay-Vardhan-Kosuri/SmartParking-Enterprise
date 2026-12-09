# SmartParking Database Schema

## Entity-Relationship Overview

```mermaid
erDiagram
    User ||--o{ UserRole : has
    Role ||--o{ UserRole : assigned_to
    Role ||--o{ RolePermission : grants
    Permission ||--o{ RolePermission : included_in
    User ||--o{ Vehicle : owns
    ParkingFacility ||--o{ ParkingZone : contains
    ParkingFacility ||--o{ ParkingSlot : has
    ParkingZone ||--o{ ParkingSlot : groups
    ParkingFacility ||--o{ ParkingRate : defines
    ParkingFacility ||--o{ OperatingHours : schedules
    ParkingFacility ||--o{ FacilityStaff : staffed_by
    User ||--o{ Reservation : books
    ParkingSlot ||--o{ Reservation : reserved_in
    Reservation ||--o{ Payment : paid_via
    Payment ||--o{ Refund : refunded_via
    Reservation ||--o| ParkingSession : tracks
    Reservation ||--o{ QRVerification : verified_by
    ParkingSlot ||--o{ MaintenanceRecord : logs
    User ||--o{ Notification : receives
    ParkingFacility ||--o{ Review : rated_by
    User ||--o{ SupportTicket : submits
    User ||--o{ AuditLog : triggers
```

## Concurrency & Integrity Guarantees
- **Primary Keys**: UUID4 across all 22 tables.
- **Unique Constraints**: `(facility, slot_code)`, `(facility, code)` for zones, `(facility, slot_type)` for rates, `(owner, license_plate)` for vehicles, `(facility, user)` for reviews.
- **Double-Booking Prevention**: `create_reservation_atomic()` locks the `ParkingSlot` row with `SELECT ... FOR UPDATE` inside `@transaction.atomic` and rejects any overlapping active window (`start_time < end_time and end_time > start_time`).
