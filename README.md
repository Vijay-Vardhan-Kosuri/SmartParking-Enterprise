# SmartParking — Enterprise Parking Slot Reservation and Management Platform

SmartParking is a full-stack, enterprise-grade smart-city parking reservation, gate verification, payment processing, and analytics platform built with **Django 5 + Django REST Framework + Channels + Celery** and **React 18 + Vite + TypeScript + Tailwind CSS**.

## Architecture Highlights

- **6-Role RBAC Enforcement**: `SUPER_ADMIN`, `PARKING_ADMIN`, `PARKING_OPERATOR`, `CUSTOMER`, `SECURITY_OFFICER`, and `FINANCE_MANAGER` with granular permission codes enforced at the API layer and protected frontend routes.
- **Concurrency-Safe Reservation Engine**: Uses `transaction.atomic()` and `select_for_update()` row locking to guarantee zero double-bookings across overlapping time windows.
- **Gate & QR Verification**: HMAC-SHA256 signed QR passes, gate check-in/check-out, late-exit overtime fee calculation, and suspicious activity flagging.
- **Sandbox Payments & PDF Receipts**: PCI-safe transaction records (no raw card/CVV storage), sandbox gateway simulation, refunds, reconciliation, and ReportLab PDF invoices.
- **Real-Time & Async Ready**: Django Channels WebSockets for live occupancy updates and Celery tasks for automatic expiration of unpaid reservations.
- **Two-Developer GitHub Workflow**: Independent `developer_1.py` and `developer_2.py` automation scripts targeting `main` via `feature/developer-1-*` and `feature/developer-2-*` pull requests.

## Quick Start

### Backend
```bash
cd backend
python -m venv .venv
.venv/Scripts/activate  # or source .venv/bin/activate on Linux/macOS
pip install -r requirements-dev.txt
cp ../.env.example ../.env
python manage.py migrate
python manage.py runserver
```

### Frontend
```bash
cd frontend
npm ci
npm run dev
```

### Docker Compose
```bash
docker compose up --build
```
