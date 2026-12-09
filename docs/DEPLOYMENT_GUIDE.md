# SmartParking Deployment Guide

## Environment Configuration
Configure `.env` from `.env.example`. Never commit `.env` or secrets.

## Docker Compose Stack
The `docker-compose.yml` provisions:
1. `mysql` (MySQL 8.0 with healthcheck)
2. `redis` (Redis 7 Alpine with healthcheck)
3. `backend` (Gunicorn WSGI / Daphne ASGI)
4. `celery` (Celery worker for reservation expiration & async tasks)
5. `frontend` (Nginx serving Vite production bundle)

## Production Checklist
- Set `DJANGO_SETTINGS_MODULE=config.settings.production`
- Set `DJANGO_DEBUG=False`
- Configure `DJANGO_ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS`
- Run `python manage.py migrate` and `python manage.py collectstatic --noinput`
