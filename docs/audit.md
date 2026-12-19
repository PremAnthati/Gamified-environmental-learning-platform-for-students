# Prakruthi baseline audit

The audit covered Django entry points, settings, URL configuration, all legacy models, serializers, views and migrations, frontend pages and shared assets, Git-tracked artifacts, and SQLite schema and migration metadata. The checkout already contained a move to `static/` and edits to the API. The work uses that checkout as its baseline.

| Priority | Finding | Implementation |
| --- | --- | --- |
| Critical | Git history includes an SSH private key, a hardcoded Django signing key, and SQLite snapshots containing account records. | Untrack sensitive artifacts, require environment configuration in production, and revoke or rotate credentials outside this repository. |
| Critical | The users router exposes account records and mutations. Any signed-in user can modify the task catalog. | Remove generic user operations, scope profile actions to the caller, and require Django admin privileges for catalog mutations. |
| Critical | Browser-supplied percentages affect points. Task completion trusts the caller and can increment avatar progress again on retry. The committed baseline can also skip the first reward because it creates an already-complete row. | Make legacy progress read-only and treat submissions as pending. Introduce verified awards and a transaction ledger in Phase 4. |
| High | The leaderboard exposes identifiable accounts publicly. Legacy browsers store long-lived API tokens and interpolate API values into HTML. | Use authenticated access, disable the prototype routes in production, and replace the prototype with a session-based client and opt-in global rankings in later phases. |
| High | Registration bypasses Django password policy. There is no verification, password reset, or meaningful role separation. | Apply Django password validation now. Add lifecycle flows and role policy in Phase 2. |
| High | The database schema allows arbitrary progress and points, and the original user-model transition does not migrate rows from the retired user table. | Preserve records from the current auth schema, validate the source schema before export, and add domain constraints and legacy score provenance in later phases. |
| Medium | The leaderboard performs per-user profile queries and task history fetches tasks per row. | Join related records, constrain result size, add pagination to new APIs, then benchmark real workflows. |
| Medium | The prototype uses localhost API URLs, simulated lesson progress and a random daily challenge. Some leaderboard labels imply time-based data unavailable in the API. | Serve the prototype through a same-origin development path. Replace simulated activities and rankings with real APIs. |
| Medium | The repository lacks executable tests, dependency locks, CI, deployment docs, and a reproducible PostgreSQL setup. | Add a PostgreSQL foundation and regression tests in Phase 1. Extend CI and frontend verification in later phases. |

## Implementation order

1. Configure PostgreSQL, preserve the legacy schema, test a SQLite transfer, and contain unsafe legacy operations.
2. Add account lifecycle, classroom membership and role policies. Define the normalized domain schema and migration strategy without changing user IDs.
3. Build versioned learning, quiz and challenge APIs. Derive learning progress from validated activities.
4. Implement authorized review, private evidence, audit trail, notifications and idempotent points transactions. Keep legacy self-reported activity distinguishable from verified activity.
5. Build the React interfaces and role-specific dashboards against real APIs.
6. Expand PostgreSQL and browser test coverage, test review concurrency, scan dependencies and secrets, and collect reproducible benchmarks.
7. Complete production deployment and CI, publish diagrams and screenshots, and write project and interview materials based on the verified implementation.

## Credential follow-up

Revoke the SSH key anywhere it was authorized and replace it where needed. Replace the old Django signing key and invalidate sessions and API tokens issued by affected deployments. Treat historical database copies as sensitive, assess access to the repository and snapshots, and reset exposed account credentials as appropriate. Git history still contains the artifacts.

## Phase 1 verification

- Six regression tests passed on PostgreSQL 14.19. Existing migrations applied to a new database, and Django detected no model changes requiring a migration.
- A rehearsal copied the workspace SQLite snapshot into a disposable PostgreSQL database. All 19 exported records matched field-for-field and sessions and API tokens were excluded. A PostgreSQL dump and restore reproduced the exported data.
- Compose configuration validated and the preview JavaScript parsed with Node. A Docker daemon was unavailable for a container startup test.
- The production deployment check reported two HSTS warnings. Subdomain enforcement and preload remain disabled pending decisions about the production domain.

## Delivery

The domain applications now cover account verification and recovery, classroom administration, seeded learning and assessments, recurring challenge periods, scoped evidence review, the reward ledger and notifications, and student, classroom and platform analytics. The React client uses the versioned, same-origin session API. The legacy implementation remains a development preview at `/legacy/`.

The later commits group the accounts, learning and verification backend, the React interface, verification and benchmarks, and the release setup. The production configuration, test images and CI require no paid resources to inspect or run locally. [Deployment and known limitations](deployment.md)

## Final verification

- PostgreSQL ran 16 passing tests with 88.61% statement coverage. The suite verifies both concurrent reward serialization and rejection without reward.
- Three React Testing Library tests and three Chromium tests passed. Chromium exercised the real Compose database and produced the screenshots in the README.
- The pinned Python runtime and npm dependency audits reported no known advisories after upgrades. The OpenAPI schema validated without warnings. The production settings check passed with explicit HTTPS and HSTS configuration inside the built image.
- The full schema imported all 19 original fixture records field-for-field into a new PostgreSQL database. Docker Compose built the frontend and backend and passed both service health checks.
