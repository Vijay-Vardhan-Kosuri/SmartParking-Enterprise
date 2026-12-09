# SmartParking System Architecture

## High-Level Component Diagram

```mermaid
flowchart LR
    Client["React + Vite + TypeScript SPA"] -->|HTTPS / REST + JWT| API["Django REST Framework API"]
    Client -->|WebSocket| WS["Django Channels (ASGI)"]
    API --> RBAC["RBAC Permission Engine"]
    API --> Engine["Concurrency-Safe Reservation Engine"]
    API --> Pay["Sandbox Payment & PDF Invoice Service"]
    API --> Gate["QR Verification & Session Gate Service"]
    API --> DB[("MySQL 8.0 Primary DB")]
    API --> Redis[("Redis Cache & Broker")]
    Redis --> Celery["Celery Background Workers"]
```

## Backend Modules (`backend/apps/`)

| App | Responsibility |
| --- | --- |
| `accounts` | Custom email user model, JWT auth, lockout, email verification, password reset, login history |
| `rbac` | Roles, permissions, `RolePermission`, `UserRole`, `HasPermission` DRF guard |
| `facilities` | `ParkingFacility`, `OperatingHours`, `FacilityStaff` |
| `parking` | `ParkingZone`, `ParkingSlot`, `ParkingRate`, `MaintenanceRecord`, WebSocket consumer |
| `vehicles` | Customer vehicles with normalized license plates |
| `reservations` | Atomic `select_for_update()` booking engine, extensions, cancellations, Celery expiry |
| `payments` | PCI-safe sandbox payments, refunds, reconciliation, ReportLab PDF receipts |
| `sessions` | `ParkingSession`, `QRVerification`, entry/exit gate control, overtime fee calculation |
| `notifications` | In-app/email/SMS notification records and WebSocket push |
| `analytics` | System/facility/financial KPIs, 14-day revenue trend, CSV & PDF exports |
| `reviews` | Verified facility ratings and reviews |
| `support` | Support tickets and admin responses |
| `audit` | Immutable `AuditLog` and `AuditContextMiddleware` |
