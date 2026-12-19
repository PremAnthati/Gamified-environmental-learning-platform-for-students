FROM node:22-bookworm-slim AS frontend
WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.13-slim AS backend
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PRAKRUTHI_FRONTEND_DIST=/app/frontend/dist
WORKDIR /app
COPY requirements/base.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --require-hashes -r /tmp/requirements.txt \
    && useradd --system --uid 10001 --no-create-home django \
    && mkdir -p /app/collected-static \
    && chown django /app/collected-static
COPY manage.py ./
COPY api/ api/
COPY accounts/ accounts/
COPY analytics/ analytics/
COPY challenges/ challenges/
COPY classrooms/ classrooms/
COPY gamification/ gamification/
COPY learning/ learning/
COPY notifications/ notifications/
COPY quizzes/ quizzes/
COPY prakruthi_backend/ prakruthi_backend/
COPY static/ static/
COPY --from=frontend /build/dist/ frontend/dist/
USER django
RUN DJANGO_SETTINGS_MODULE=prakruthi_backend.production \
    DJANGO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(64))')" \
    DJANGO_ALLOWED_HOSTS=example.invalid PUBLIC_APP_URL=https://example.invalid \
    python manage.py collectstatic --noinput
EXPOSE 8000
CMD ["gunicorn", "prakruthi_backend.wsgi:application", "--no-control-socket", "--bind", "0.0.0.0:8000", "--access-logfile", "-", "--access-logformat", "%(m)s %(U)s %(s)s %(L)s", "--error-logfile", "-", "--workers", "2"]
