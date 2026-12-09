# Developer 1 Guide — Auth, RBAC, Facilities & Admin Dashboards

## Owned Scope
- `backend/apps/accounts/`, `backend/apps/rbac/`, `backend/apps/facilities/`, `backend/apps/parking/`, `backend/apps/audit/`
- `frontend/src/pages/LoginPage.tsx`, `RegisterPage.tsx`, `FacilitiesPage.tsx`, `UsersRbacPage.tsx`
- `frontend/src/dashboards/SuperAdminDashboard.tsx`, `ParkingAdminDashboard.tsx`
- `developer_1.py` & `docs/developer_1_tasks.json`

## Running Automation
```bash
gh auth login  # or export GITHUB_TOKEN=...
python developer_1.py --dry-run
python developer_1.py --max-tasks 1
```
