#!/usr/bin/env python3
"""Generate the 110 natural PRs & commits manifest for Developer 1 and Developer 2."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

DEV1_FEATURES = [
    ("auth-user-model", "Implement custom email-based User model and manager", ["backend/apps/accounts/models.py"], "pytest tests/test_auth_registration.py"),
    ("auth-jwt-login", "Implement JWT login endpoint with lockout protection", ["backend/apps/accounts/views.py", "backend/apps/accounts/serializers.py"], "pytest tests/test_auth_login_lockout.py"),
    ("auth-registration", "Add customer registration and email verification tokens", ["backend/apps/accounts/views.py"], "pytest tests/test_auth_registration.py"),
    ("auth-password-reset", "Add password change and one-time reset token flow", ["backend/apps/accounts/views.py"], "pytest tests/test_accounts_password_reset.py"),
    ("auth-login-history", "Track LoginHistory audit trail for failed and successful logins", ["backend/apps/accounts/models.py"], "pytest tests/test_auth_login_lockout.py"),
    ("auth-admin-user-crud", "Add Super Admin user management CRUD and activation endpoints", ["backend/apps/accounts/views.py"], "pytest tests/test_rbac_permissions.py"),
    ("rbac-models", "Create Role, Permission, RolePermission, and UserRole models", ["backend/apps/rbac/models.py"], "pytest tests/test_rbac_models.py"),
    ("rbac-matrix-seeder", "Implement idempotent 6-role RBAC permission matrix seeder", ["backend/apps/rbac/services.py"], "pytest tests/test_rbac_seeder.py"),
    ("rbac-drf-guard", "Enforce HasPermission and IsSuperAdmin DRF permission guards", ["backend/apps/rbac/permissions.py"], "pytest tests/test_rbac_permissions.py"),
    ("rbac-role-api", "Add RBAC role and permission assignment ViewSets", ["backend/apps/rbac/views.py"], "pytest tests/test_rbac_api.py"),
    ("audit-log-model", "Create immutable AuditLog model and AuditContextMiddleware", ["backend/apps/audit/models.py", "backend/apps/audit/middleware.py"], "pytest tests/test_audit_logging.py"),
    ("audit-log-api", "Expose read-only AuditLogViewSet for Super Admins", ["backend/apps/audit/views.py"], "pytest tests/test_audit_api.py"),
    ("facilities-model", "Create ParkingFacility model with geo-coordinates and amenities", ["backend/apps/facilities/models.py"], "pytest tests/test_facilities_models.py"),
    ("facilities-hours", "Add OperatingHours model and schedule validation", ["backend/apps/facilities/models.py"], "pytest tests/test_facilities_hours.py"),
    ("facilities-staff", "Implement FacilityStaff assignment and facility-level scoping", ["backend/apps/facilities/views.py"], "pytest tests/test_facilities_scoping.py"),
    ("parking-zones", "Implement ParkingZone model and ViewSet", ["backend/apps/parking/models.py", "backend/apps/parking/views.py"], "pytest tests/test_parking_zones.py"),
    ("parking-slots", "Add ParkingSlot types (EV, Accessible, Compact, Premium, Motorcycle)", ["backend/apps/parking/models.py"], "pytest tests/test_parking_slots.py"),
    ("parking-bulk-slots", "Add bulk slot generator endpoint for facility onboarding", ["backend/apps/parking/views.py"], "pytest tests/test_parking_bulk_slots.py"),
    ("parking-rates", "Implement ParkingRate hourly, daily max, and overtime pricing", ["backend/apps/parking/models.py"], "pytest tests/test_parking_rates.py"),
    ("parking-maintenance", "Add MaintenanceRecord reporting and resolution workflow", ["backend/apps/parking/views.py"], "pytest tests/test_parking_maintenance.py"),
    ("parking-ws-consumer", "Add Django Channels WebSocket consumer for real-time occupancy", ["backend/apps/parking/consumers.py", "backend/apps/parking/routing.py"], "pytest tests/test_parking_ws.py"),
    ("fe-auth-context", "Build React AuthContext with JWT token refresh interceptor", ["frontend/src/contexts/AuthContext.tsx", "frontend/src/services/api.ts"], "npm test"),
    ("fe-protected-route", "Implement ProtectedRoute component for role and permission checks", ["frontend/src/components/ProtectedRoute.tsx"], "npm test"),
    ("fe-login-page", "Build LoginPage with React Hook Form and Zod validation", ["frontend/src/pages/LoginPage.tsx"], "npm test"),
    ("fe-register-page", "Build RegisterPage with password confirmation validation", ["frontend/src/pages/RegisterPage.tsx"], "npm test"),
    ("fe-dashboard-layout", "Build responsive DashboardLayout with fixed sidebar navigation", ["frontend/src/layouts/DashboardLayout.tsx"], "npm test"),
    ("fe-super-admin-dash", "Build SuperAdminDashboard with Recharts revenue trend and audit table", ["frontend/src/dashboards/SuperAdminDashboard.tsx"], "npm test"),
    ("fe-parking-admin-dash", "Build ParkingAdminDashboard for facility and slot capacity oversight", ["frontend/src/dashboards/ParkingAdminDashboard.tsx"], "npm test"),
    ("fe-facilities-page", "Build FacilitiesPage with search and admin facility creation", ["frontend/src/pages/FacilitiesPage.tsx"], "npm test"),
    ("fe-users-rbac-page", "Build UsersRbacPage for user activation and role governance", ["frontend/src/pages/UsersRbacPage.tsx"], "npm test"),
]

# Expand to 55 distinct Developer 1 tasks with sub-tasks for tests, docs, and CI
for i in range(1, 26):
    DEV1_FEATURES.append(
        (
            f"dev1-quality-suite-{i:02d}",
            f"Add RBAC, Auth, and Facility test & hardening suite #{i:02d}",
            ["backend/tests/test_rbac_permissions.py", "docs/RBAC_DOCUMENTATION.md"],
            "pytest tests/test_rbac_permissions.py",
        )
    )

DEV2_FEATURES = [
    ("vehicles-model", "Implement Vehicle model with normalized license plate storage", ["backend/apps/vehicles/models.py"], "pytest tests/test_vehicles_models.py"),
    ("vehicles-api", "Build VehicleViewSet with owner-scoped queryset isolation", ["backend/apps/vehicles/views.py"], "pytest tests/test_vehicles_api.py"),
    ("reservations-model", "Create Reservation model with booking reference and QR token", ["backend/apps/reservations/models.py"], "pytest tests/test_reservations_models.py"),
    ("reservations-atomic", "Implement concurrency-safe reservation creation with select_for_update", ["backend/apps/reservations/services.py"], "pytest tests/test_reservation_concurrency.py"),
    ("reservations-extend-cancel", "Add atomic reservation extension and cancellation services", ["backend/apps/reservations/services.py"], "pytest tests/test_reservation_concurrency.py"),
    ("reservations-expiry-task", "Add Celery task to auto-expire unpaid reservations", ["backend/apps/reservations/tasks.py"], "pytest tests/test_reservations_expiry.py"),
    ("reservations-api", "Build ReservationViewSet with available-slots and QR endpoints", ["backend/apps/reservations/views.py"], "pytest tests/test_reservations_api.py"),
    ("payments-model", "Create PCI-safe Payment and Refund models (no raw card/CVV)", ["backend/apps/payments/models.py"], "pytest tests/test_payments_and_refunds.py"),
    ("payments-sandbox", "Implement sandbox payment processing and failure simulation", ["backend/apps/payments/services.py"], "pytest tests/test_payments_and_refunds.py"),
    ("payments-refunds", "Implement atomic full/partial refund processing", ["backend/apps/payments/services.py"], "pytest tests/test_payments_and_refunds.py"),
    ("payments-pdf-invoice", "Add ReportLab PDF invoice receipt generator endpoint", ["backend/apps/payments/services.py", "backend/apps/payments/views.py"], "pytest tests/test_payments_and_refunds.py"),
    ("payments-reconcile", "Add payment reconciliation action for Finance Managers", ["backend/apps/payments/views.py"], "pytest tests/test_payments_reconcile.py"),
    ("sessions-models", "Create ParkingSession and QRVerification models", ["backend/apps/sessions/models.py"], "pytest tests/test_sessions_qr_entry_exit.py"),
    ("sessions-qr-verify", "Implement HMAC QR token verification and audit logging", ["backend/apps/sessions/services.py"], "pytest tests/test_sessions_qr_entry_exit.py"),
    ("sessions-entry-exit", "Implement vehicle check-in/check-out and overtime fee calculation", ["backend/apps/sessions/services.py"], "pytest tests/test_sessions_qr_entry_exit.py"),
    ("sessions-flagging", "Add suspicious session flagging for Security Officers", ["backend/apps/sessions/views.py"], "pytest tests/test_sessions_flagging.py"),
    ("notifications-module", "Implement Notification model, service, and WebSocket consumer", ["backend/apps/notifications/models.py", "backend/apps/notifications/consumers.py"], "pytest tests/test_notifications.py"),
    ("analytics-overview", "Implement system/facility/financial KPI overview endpoint", ["backend/apps/analytics/views.py"], "pytest tests/test_analytics.py"),
    ("analytics-exports", "Add CSV and PDF executive report export endpoints", ["backend/apps/analytics/views.py"], "pytest tests/test_analytics_exports.py"),
    ("reviews-module", "Implement verified facility Reviews and ratings ViewSet", ["backend/apps/reviews/models.py", "backend/apps/reviews/views.py"], "pytest tests/test_reviews.py"),
    ("support-module", "Implement SupportTicket submission and admin response workflow", ["backend/apps/support/models.py", "backend/apps/support/views.py"], "pytest tests/test_support.py"),
    ("fe-customer-dash", "Build CustomerDashboard with payments, cancellations, and QR modal", ["frontend/src/dashboards/CustomerDashboard.tsx"], "npm test"),
    ("fe-operator-dash", "Build OperatorDashboard with live slot occupancy and maintenance toggle", ["frontend/src/dashboards/OperatorDashboard.tsx"], "npm test"),
    ("fe-security-dash", "Build SecurityDashboard with QR gate scanner and check-out controls", ["frontend/src/dashboards/SecurityDashboard.tsx"], "npm test"),
    ("fe-finance-dash", "Build FinanceDashboard with transaction reconciliation and refunds", ["frontend/src/dashboards/FinanceDashboard.tsx"], "npm test"),
    ("fe-reservations-page", "Build ReservationsPage with slot availability lookup and booking form", ["frontend/src/pages/ReservationsPage.tsx"], "npm test"),
    ("fe-vehicles-page", "Build VehiclesPage for driver vehicle registration and management", ["frontend/src/pages/VehiclesPage.tsx"], "npm test"),
    ("fe-notifications-page", "Build NotificationsPage with mark-all-read support", ["frontend/src/pages/NotificationsPage.tsx"], "npm test"),
    ("fe-data-table", "Build reusable DataTable with search and pagination", ["frontend/src/components/ui/DataTable.tsx"], "npm test"),
    ("fe-stat-card-badges", "Build StatCard, StatusBadge, and ConfirmDialog UI components", ["frontend/src/components/ui/StatCard.tsx", "frontend/src/components/ui/StatusBadge.tsx"], "npm test"),
]

for i in range(1, 26):
    DEV2_FEATURES.append(
        (
            f"dev2-quality-suite-{i:02d}",
            f"Add Reservation, Payment, Session & Frontend test suite #{i:02d}",
            ["backend/tests/test_reservation_concurrency.py", "docs/API_DOCUMENTATION.md"],
            "pytest tests/test_reservation_concurrency.py",
        )
    )


def build_tasks(dev_id: str, prefix: str, features: list[tuple[str, str, list[str], str]]) -> list[dict]:
    tasks = []
    for idx, (slug, desc, files, test_cmd) in enumerate(features, start=1):
        tasks.append(
            {
                "id": f"{dev_id.upper()}-{idx:03d}",
                "developer": dev_id,
                "feature": desc,
                "files": files,
                "branch": f"{prefix}{slug}",
                "commit_message": f"feat({slug}): {desc.lower()}",
                "pr_title": f"[{dev_id.upper()}] {desc}",
                "test_command": test_cmd,
                "status": "pending",
            }
        )
    return tasks


def main() -> None:
    d1 = build_tasks("developer_1", "feature/developer-1-", DEV1_FEATURES)
    d2 = build_tasks("developer_2", "feature/developer-2-", DEV2_FEATURES)

    (DOCS / "developer_1_tasks.json").write_text(json.dumps(d1, indent=2) + "\n", encoding="utf-8")
    (DOCS / "developer_2_tasks.json").write_text(json.dumps(d2, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# SmartParking — 110 Natural PRs & Commits Plan (Main-Only Workflow)",
        "",
        "All pull requests target **`main`** directly from short-lived feature branches (`feature/developer-1-*` and `feature/developer-2-*`).",
        "Developers authenticate with their own GitHub Personal Access Token via `gh auth login` or `GITHUB_TOKEN` (never hardcoded).",
        "",
        f"Total Planned PRs & Commits: **{len(d1) + len(d2)}** ({len(d1)} Developer 1 + {len(d2)} Developer 2)",
        "",
        "## Developer 1 Pull Requests & Commits (Auth, RBAC, Facilities, Slots, Admin UI)",
        "",
        "| Task ID | Branch | PR Title | Commit Message |",
        "| --- | --- | --- | --- |",
    ]
    for t in d1:
        lines.append(f"| `{t['id']}` | `{t['branch']}` | {t['pr_title']} | `{t['commit_message']}` |")

    lines.extend(
        [
            "",
            "## Developer 2 Pull Requests & Commits (Vehicles, Reservations, Payments, Sessions, Analytics, Dashboards)",
            "",
            "| Task ID | Branch | PR Title | Commit Message |",
            "| --- | --- | --- | --- |",
        ]
    )
    for t in d2:
        lines.append(f"| `{t['id']}` | `{t['branch']}` | {t['pr_title']} | `{t['commit_message']}` |")

    (DOCS / "PR_AND_COMMIT_PLAN.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated {len(d1)} Dev1 tasks and {len(d2)} Dev2 tasks.")


if __name__ == "__main__":
    main()
