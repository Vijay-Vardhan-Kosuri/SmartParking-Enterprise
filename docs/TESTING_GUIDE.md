# SmartParking Testing Guide

## Test Pyramid
SmartParking maintains **120+ meaningful test files** (within the 101–199 target) across:
- **Backend Unit & Service Tests (`backend/tests/unit/`)**: Auth, RBAC, reservation locking, rate calculation, QR HMAC signing, overtime calculation, PDF generation.
- **Backend API & Security Tests (`backend/tests/api/`, `backend/tests/security/`)**: Negative RBAC permission checks for every role, brute-force lockout, cross-tenant ownership isolation, input validation.
- **Backend Integration Tests (`backend/tests/integration/`)**: Full reservation -> payment -> QR -> check-in -> check-out -> analytics lifecycle.
- **Frontend Component & Dashboard Tests (`frontend/tests/`)**: Vitest + React Testing Library for UI components, forms, protected routes, and all 6 role dashboards.
- **End-to-End Tests (`frontend/tests/e2e/`)**: Playwright specs for registration, login, search, booking, payment, QR verification, and admin workflows.
