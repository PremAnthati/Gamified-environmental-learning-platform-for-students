# Prakruthi

Prakruthi helps students learn practical environmental concepts and record activities such as conservation and waste reduction. The development preview includes a legacy activity catalog, submission history, an avatar selector, and historical progress and scores. New preview submissions are pending and earn no points. Classroom assignment, verified rewards, and the React client are scheduled in the project plan.

## Run locally with Docker Compose

Requires Docker Engine or Docker Desktop with Compose.

1. Copy `.env.example` to `.env` and set a password for the local PostgreSQL instance.
2. Run `docker compose up --build`. The web service applies migrations after PostgreSQL becomes reachable.
3. Open `http://localhost:8000/` and register a local account. On a fresh database the task catalog is empty.
4. Use `docker compose exec web python manage.py createsuperuser` and sign in at `/admin/` to add tasks to the local catalog.

The database is stored in a named volume. `docker compose down` stops the services and retains the volume.

## Run migrations and tests without Docker

Use Python 3.13 and PostgreSQL 14 or later. Create a local database and a development role that can create the disposable pytest database.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements/dev.txt
```

Set `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` and `POSTGRES_PORT` for your database. Django defaults to `prakruthi` for the database and role, and `127.0.0.1:5432` for the address.

```sh
python manage.py migrate
python manage.py makemigrations --check --dry-run
python -m pytest
python manage.py runserver
```

## Architecture and operations

Django and Django REST Framework run in one process and use PostgreSQL via Psycopg. The existing Django ORM models and migrations preserve the legacy data shape. The preview serves the HTML and API from one origin. `/health/live/` probes the process and `/health/ready/` probes database connectivity. Readiness does not check migration state.

- [Baseline audit and phased implementation plan](docs/audit.md)
- [PostgreSQL migration, backup, restore and deployment settings](docs/database.md)
- [Architecture decision on PostgreSQL and compatibility](docs/adr/0001-postgresql-and-legacy-data.md)

Phase 1 is a local preview and deployment foundation. Production settings expose the Django admin and health checks. Public learner access, OpenAPI docs, screenshots, performance results, and production deployment are later milestones.
