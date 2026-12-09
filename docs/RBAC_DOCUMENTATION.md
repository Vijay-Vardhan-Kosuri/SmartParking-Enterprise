# SmartParking RBAC Documentation

## Role Hierarchy & Authority

| Role Code | Display Name | Scope |
| --- | --- | --- |
| `SUPER_ADMIN` | Super Admin | Full platform governance, user/role management, audit logs, system analytics |
| `PARKING_ADMIN` | Parking Administrator | Assigned facilities, zones, slots, pricing rates, staff assignment, facility analytics |
| `PARKING_OPERATOR` | Parking Operator / Attendant | Slot occupancy updates, QR verification, entry/exit check-in/out, damage reporting |
| `CUSTOMER` | Customer / Driver | Search facilities, reserve slots, manage vehicles, pay, cancel/extend, QR pass, reviews, tickets |
| `SECURITY_OFFICER` | Security / Gate Officer | Gate QR verification, vehicle plate check, entry/exit logging, flag suspicious sessions |
| `FINANCE_MANAGER` | Finance Manager | View all transactions, reconcile payments, process authorized refunds, export financial reports |

## Backend Enforcement
Every DRF `ViewSet` and `APIView` enforces `HasPermission` against `ROLE_PERMISSION_MATRIX` and database `RolePermission` / `UserRole` records, combined with queryset-level object ownership and facility staff scoping. Frontend `ProtectedRoute` guards mirror these roles for UX, never as a security boundary.
