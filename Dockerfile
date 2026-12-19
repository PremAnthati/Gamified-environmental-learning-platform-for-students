FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements/base.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --require-hashes -r /tmp/requirements.txt \
    && useradd --system --uid 10001 --no-create-home django
COPY manage.py ./
COPY api/ api/
COPY prakruthi_backend/ prakruthi_backend/
COPY static/ static/
USER django
