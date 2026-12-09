# SmartParking API Documentation

Base URL: `/api/v1/`
OpenAPI Schema: `/api/v1/schema/`
Swagger UI: `/api/v1/docs/`

## Key Endpoints

### Authentication & Users
- `POST /api/v1/auth/register/` — Register a Customer account and return JWT tokens
- `POST /api/v1/auth/login/` — Obtain JWT access + refresh tokens (with lockout protection)
- `POST /api/v1/auth/logout/` — Blacklist refresh token
- `POST /api/v1/auth/token/refresh/` — Rotate access/refresh tokens
- `GET/PATCH /api/v1/auth/profile/` — Retrieve or update own profile
- `CRUD /api/v1/auth/users/` — Super Admin user management + `activate/`, `deactivate/`, `login-history/`

### Facilities & Slots
- `CRUD /api/v1/facilities/locations/` — Parking facilities
- `CRUD /api/v1/facilities/hours/` — Operating hours
- `CRUD /api/v1/facilities/staff/` — Facility staff assignments
- `CRUD /api/v1/parking/zones/` — Parking zones
- `CRUD /api/v1/parking/slots/` — Parking slots + `update-status/`, `bulk-generate/`
- `CRUD /api/v1/parking/rates/` — Hourly/daily/overtime pricing policies
- `CRUD /api/v1/parking/maintenance/` — Maintenance & damage reports + `resolve/`

### Reservations, Payments & Gate Sessions
- `CRUD /api/v1/vehicles/` — Customer vehicles
- `CRUD /api/v1/reservations/` — Bookings + `cancel/`, `extend/`, `qr-code/`, `available-slots/`
- `GET /api/v1/payments/transactions/` — Transactions + `pay/`, `refund/`, `reconcile/`, `invoice/`
- `GET /api/v1/sessions/records/` — Sessions + `verify-qr/`, `check-in/`, `check-out/`, `flag/`
- `GET /api/v1/analytics/overview/`, `export/csv/`, `export/pdf/`
- `CRUD /api/v1/reviews/`, `CRUD /api/v1/support/tickets/`, `GET /api/v1/audit/logs/`
