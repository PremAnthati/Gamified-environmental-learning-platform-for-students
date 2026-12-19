# Deployment and security

## Production deployment

Use the supplied image with a container host or VM that supports persistent services, and a managed PostgreSQL instance that meets your retention and backup requirements. A local TLS reverse proxy and PostgreSQL instance can serve a staging rehearsal without paid infrastructure. No cloud accounts or workloads are provisioned by this repository.

1. Configure PostgreSQL and TLS. Supply `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`, and `POSTGRES_SSLMODE=verify-full`. Place the provider's CA certificate where libpq expects it or configure `PGSSLROOTCERT`.
2. Inject `DJANGO_SETTINGS_MODULE=prakruthi_backend.production`, a generated `DJANGO_SECRET_KEY`, the explicit `DJANGO_ALLOWED_HOSTS` list, and the HTTPS browser origin as `PUBLIC_APP_URL`. Set `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, and `DEFAULT_FROM_EMAIL` for authenticated SMTP with STARTTLS. Add an explicit `DJANGO_CSRF_TRUSTED_ORIGINS` only when the deployment requires it.
3. Build and publish the image to your registry. The build compiles Vite and collects Django admin assets. Run `python manage.py migrate --noinput`, optionally `python manage.py seed_curriculum`, and run `python manage.py check --deploy` with the production environment as a release job before starting Gunicorn. Take a backup before applying migrations to existing data.
4. Run the image behind the HTTPS reverse proxy. Set `DJANGO_TRUST_HTTPS_PROXY=1` only when the proxy overwrites the scheme header and direct client access to Gunicorn is blocked. Configure an upload limit of 4 MiB at the edge. Keep paths for verification and reset links out of query-string access logs.
5. Point health probes to `/health/live/` and `/health/ready/` with the configured host and scheme. Test verification email, a private evidence upload, teacher review, and admin login before enabling public traffic.

Enable HSTS subdomain enforcement and preload only after reviewing every subdomain and the preload requirements. The deployment check reports these settings as warnings when they are disabled. Supported configuration and production checks are described in the [Django deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/).

## Managed PostgreSQL deployment option

For Render, configure a Docker web service from the repository, select the root Dockerfile, set `PORT=8000`, and use `/health/ready/` as the health check path. Put Render Postgres in the same region and copy its internal database host, role, database and password into the `POSTGRES_*` settings. Render documents that its internal database connection uses a self-signed certificate, so its prescribed TLS mode is `require`. If using another provider with a trusted CA, use `verify-full`. Run migrations from a secured release runner that can reach the database. Render's web service pre-deploy command requires a paid compute plan. Local Compose is the no-cost rehearsal path. [Render Docker services](https://render.com/docs/docker), [Render Postgres connections](https://render.com/docs/postgresql-creating-connecting), [Render release steps](https://render.com/docs/deploys)

## Verified controls and limitations

| Area | Control and limitation |
| --- | --- |
| Account and role security | Public registration creates inactive student accounts. Verification and reset links expire after one hour. The new API uses Django sessions with a 12-hour expiry, CSRF enforcement, secure cookies in production, and Django password validation and hashing. Role changes use privileged admin tools. Legacy users retain their existing login state and have no verified contact record by default. |
| Brute force and abuse | Account endpoints use DRF's IP-scoped throttling. Its default cache is per process and its counters are approximate. Configure edge rate limits before public use. Email delivery is synchronous, and a retryable mail queue is future work. Verify SMTP deliverability in the target environment. |
| Access control | Classroom, submissions, evidence and notifications use server-side ownership scopes. Evidence is decoded, size- and pixel-limited, normalized to JPEG, stored in PostgreSQL and served with private no-store caching. Backups include evidence. Restrict access to the database and backup exports, and define a retention policy before using real student data. |
| Rewards | Student requests cannot specify points, review status or progress percentages. Course progress derives from recorded reading and passed quizzes. Lesson completion is a student attestation and quiz pass is an assessment. Only approved challenges prompt a verified activity reward. |
| Browser and logging | Same-origin deployment avoids cross-origin credential exchange. React renders text values without HTML interpretation. Request logging uses paths without query strings in the image's default command. Swagger's assets are loaded from a CDN under the default package settings. |
| Historical credentials | The original repository history includes a private SSH key, a Django signing key and SQLite copies. Rotate and revoke affected credentials and review repository exposure. The latest branch removes those files from tracking and preserves the original local copies. The repository history has not been rewritten. |
| Operational scope | Readiness confirms a database connection. The release procedure runs migrations separately. Classroom and daily streak boundaries use the configured Django time zone. This project does not claim institution-specific privacy compliance or a formal security certification. |

CI runs dependency advisory checks and scans the current checkout for secrets. Review scan updates before release. The legacy prototype and its token API are exposed only under development settings.
