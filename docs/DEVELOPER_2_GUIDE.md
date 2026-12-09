# Developer 2 Guide — Reservations, Payments, Gate Sessions & Analytics

## Owned Scope
- `backend/apps/vehicles/`, `backend/apps/reservations/`, `backend/apps/payments/`, `backend/apps/sessions/`, `backend/apps/notifications/`, `backend/apps/analytics/`, `backend/apps/reviews/`, `backend/apps/support/`
- `frontend/src/pages/ReservationsPage.tsx`, `VehiclesPage.tsx`, `NotificationsPage.tsx`
- `frontend/src/dashboards/CustomerDashboard.tsx`, `OperatorDashboard.tsx`, `SecurityDashboard.tsx`, `FinanceDashboard.tsx`
- `developer_2.py` & `docs/developer_2_tasks.json`

## Running Automation
```bash
gh auth login  # or export GITHUB_TOKEN=...
python developer_2.py --dry-run
python developer_2.py --max-tasks 1
```
