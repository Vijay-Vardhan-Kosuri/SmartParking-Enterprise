# SmartParking Testing & Deployment Guide

## Running Tests Locally

### Backend (Pytest + Coverage)
```bash
cd backend
.venv/Scripts/pytest.exe --cov=apps --cov-report=term-missing
```

### Frontend (Vitest + Playwright)
```bash
cd frontend
npm test
npm run build
npx playwright test
```

## Production Deployment

1. Copy `.env.example` to `.env` and set strong `DJANGO_SECRET_KEY`, `DB_PASSWORD`, `QR_SIGNING_SECRET`, and `DJANGO_ALLOWED_HOSTS`.
2. Run `docker compose up -d --build`.
3. Run migrations inside backend container:
   ```bash
   docker compose exec backend python manage.py migrate
   ```
4. Collect static assets if serving via Whitenoise/Nginx:
   ```bash
   docker compose exec backend python manage.py collectstatic --noinput
   ```
