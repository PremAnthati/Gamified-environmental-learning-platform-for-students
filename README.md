# Prakruthi

Prakruthi is an environmental learning platform for students and educators. Students read lessons, take quizzes, submit evidence of environmental activities, and track their progress. Teachers manage classrooms and verify submissions. Administrators manage content, user roles, moderation, and audit history.

The project addresses a common classroom problem. It is easy to assign an environmental activity and hard to keep self-reports, evidence, teacher decisions, and rewards consistent across several tools. Prakruthi records each step and distinguishes reported activity from verified work.

![Prakruthi landing page](docs/screenshots/landing.png)

![Student dashboard after a quiz and approved submission](docs/screenshots/student-dashboard.png)

## Local setup

1. Copy `.env.example` to `.env`. Set a local `POSTGRES_PASSWORD` and a unique `DJANGO_SECRET_KEY`.
2. Run `docker compose up --build`, then open [Prakruthi on localhost](http://localhost:8000/).
3. Register a new student. The development server prints verification and password reset emails to `docker compose logs web`. Treat the development log as sensitive.

Compose starts PostgreSQL, applies migrations, and installs six introductory modules and the badge catalog. The database uses a named volume. `docker compose down` retains that volume.

To create a development-only demo classroom with student, teacher, administrator and active challenge, run the command below. Pass the password from your shell environment. The command refuses to replace existing demo accounts.

```sh
read -r -s PRAKRUTHI_DEMO_PASSWORD
export PRAKRUTHI_DEMO_PASSWORD
docker compose exec -e PRAKRUTHI_DEMO_PASSWORD web python manage.py seed_demo
```

Sign in with `demo-student`, `demo-teacher`, or `demo-admin`. For regular setup, use `python manage.py createsuperuser` and assign trusted staff to the `Teachers` group in Django admin. Public registration creates student accounts only.

## Stack and architecture

- Python 3.13, Django 5.2 LTS, Django REST Framework, Psycopg and PostgreSQL 16 in Compose
- React, TypeScript, Tailwind CSS and Vite
- Django sessions, CSRF-protected requests, private evidence, and role-based access
- Pytest, pytest-django, React Testing Library, Playwright, Docker and GitHub Actions

```mermaid
flowchart LR
    Browser["React browser client"] -->|Session and CSRF| API["Django REST /api/v1"]
    Staff["Administrator"] --> Admin["Django admin"]
    subgraph Django["Django modular monolith"]
      API --> Domain["Accounts, classrooms, learning, quizzes and challenges"]
      Domain --> Rewards["Review audit, points ledger and notifications"]
      Admin --> Domain
      API --> Analytics["Analytics and rankings"]
    end
    Domain --> Database[("PostgreSQL")]
    Rewards --> Database
    Analytics --> Database
    Domain --> SMTP["SMTP mail delivery"]
```

```mermaid
erDiagram
    USER ||--o| ACCOUNT : verifies
    USER ||--o{ MEMBERSHIP : joins
    CLASSROOM ||--o{ MEMBERSHIP : includes
    CLASSROOM ||--o{ MODULE_ASSIGNMENT : assigns
    MODULE ||--o{ MODULE_ASSIGNMENT : assigned
    MODULE ||--o{ LESSON : contains
    USER ||--o{ LESSON_COMPLETION : records
    LESSON ||--o{ LESSON_COMPLETION : tracked
    MODULE ||--o{ QUIZ : assesses
    QUIZ ||--o{ QUESTION : contains
    QUESTION ||--o{ CHOICE : offers
    QUIZ ||--o{ ATTEMPT : receives
    USER ||--o{ ATTEMPT : submits
    ATTEMPT ||--|{ ANSWER : contains
    CLASSROOM o|--o{ CHALLENGE : hosts
    CHALLENGE ||--o{ SUBMISSION : receives
    USER ||--o{ SUBMISSION : submits
    SUBMISSION ||--|| EVIDENCE : stores
    SUBMISSION ||--o| REVIEW : verified_by
    REVIEW ||--o| NOTIFICATION : creates
    SUBMISSION o|--o| POINTS_TRANSACTION : may_award
    QUIZ o|--o{ POINTS_TRANSACTION : may_award
    USER ||--o{ POINTS_TRANSACTION : earns
    USER ||--o{ ACHIEVEMENT : earns
    BADGE ||--o{ ACHIEVEMENT : identifies
```

## API and tests

OpenAPI is served at `/api/v1/schema/`, with Swagger at `/api/v1/docs/`. The app serves the React build and API from the same origin. Liveness and PostgreSQL readiness are available at `/health/live/` and `/health/ready/`.

For a native setup, create a PostgreSQL database and configure `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, and `POSTGRES_PORT`. Use a test database role with permission to create a disposable database.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements/dev.txt
python manage.py migrate
python manage.py seed_curriculum
python manage.py makemigrations --check --dry-run
python -m pytest --cov --cov-fail-under=80
npm --prefix frontend ci
npm --prefix frontend test
npm --prefix frontend run build
python manage.py runserver
```

To run Playwright, install Chromium with `cd frontend && npx playwright install chromium`. Run `seed_demo` in a fresh local database and set the same `PRAKRUTHI_DEMO_PASSWORD` in the Playwright shell. With Django serving the built client, run `npm run test:e2e` from `frontend/`. Set `PLAYWRIGHT_BASE_URL` if the server uses a different address.

## Operations and evaluation

- [Baseline audit and implementation stages](docs/audit.md)
- [PostgreSQL transfer, backup and recovery](docs/database.md)
- [Deployment and security assessment](docs/deployment.md)
- [Measured performance](docs/performance.md)
- [Database migration decision](docs/adr/0001-postgresql-and-legacy-data.md) and [verification design](docs/adr/0002-verification-and-points.md)
- [Resume bullets and interview preparation](docs/portfolio.md)

Future work includes content versioning, institution-configurable retention and time zones, shared distributed rate limiting, and performance testing on representative school-sized data.
